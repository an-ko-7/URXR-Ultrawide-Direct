// SPDX-License-Identifier: GPL-2.0-or-later
// Uses KWin's effect API and the offscreen rendering pattern from KDE Zoom.
#include "config-kwin.h"
#include "reconstruction.h"
#include "effect/effect.h"
#include "effect/effecthandler.h"
#include "core/rendertarget.h"
#include "core/renderviewport.h"
#include "opengl/glframebuffer.h"
#include "opengl/glshader.h"
#include "opengl/glshadermanager.h"
#include "opengl/gltexture.h"
#include "opengl/glvertexbuffer.h"
#include "cursor.h"
#include "scene/cursoritem.h"
#include "scene/workspacescene.h"
#include <QPointer>
#include <QDebug>
#include <cmath>

namespace KWin {
class TextCurve final : public Effect {
    QPointer<LogicalOutput> output;
    std::unique_ptr<GLTexture> texture;
    std::unique_ptr<GLFramebuffer> fbo;
    std::unique_ptr<GLVertexBuffer> mesh;
    std::unique_ptr<CursorItem> pointer;
    std::unique_ptr<GLShader> cubic;
    bool attempted = false;
    bool broken = false;
    quint64 frames = 0, passthrough = 0, captures = 0;
    bool offscreen = false;

    // Project the same cylinder as tools/timing.py. Both the cursor hotspot
    // and mesh use this single forward transform in normalized coordinates.
    static QPointF project(double u, double v) {
        constexpr double b = 35.0 * std::numbers::pi / 180;
        static const double a = b - std::asin(std::sin(b)/3);
        static const double nearZ = 1000 - 1500*(1-std::cos(a));
        const double theta = (2*u-1)*a;
        const double scale = nearZ/(1000 - 1500*(1-std::cos(theta)));
        return {.5 + .5*std::sin(theta)*scale/a, .5 + (v-.5)*scale};
    }
    void positionPointer() {
        if (!pointer || !output) return;
        const auto g = output->geometryF();
        const auto pos = effects->cursorPos();
        const auto p = project(pos.x()/g.width(),pos.y()/g.height());
        pointer->setPosition({p.x()*g.width(),p.y()*g.height()});
    }
    void flat() {
        if (pointer) {
            pointer.reset();
            effects->showCursor();
        }
    }
    void disable() {
        broken = true;
        flat();
        effects->addRepaintFull();
    }
    bool ready(QSize size, GLenum format) {
        if (texture && texture->size()==size && texture->internalFormat()==format)
            return fbo && fbo->valid() && mesh;
        mesh.reset();
        fbo.reset();
        texture = GLTexture::allocate(format, size);
        if (!texture) return false;
        texture->setFilter(GL_LINEAR);
        texture->setWrapMode(GL_CLAMP_TO_EDGE);
        fbo = std::make_unique<GLFramebuffer>(texture.get());
        if (!fbo->valid()) return false;
        constexpr int N=512;
        std::array<GLVertex2D,2*(N+1)> vertices;
        for(int i=0;i<=N;++i) {
            const double u=double(i)/N;
            for (int j=0;j<=1;++j) {
                const auto p=project(u,j);
                vertices[2*i+j] = {QVector2D(p.x()*size.width(),p.y()*size.height()), QVector2D(u,1-j)};
            }
        }
        mesh=std::make_unique<GLVertexBuffer>(GLVertexBuffer::Static);
        mesh->setVertices(vertices);
        return true;
    }
public:
    TextCurve() {
        const auto screens=effects->screens();
        if (screens.size()!=1) {broken=true;return;}
        output=screens.front();
        connect(effects,&EffectsHandler::screenRemoved,this,&TextCurve::disable);
        connect(effects,&EffectsHandler::screenAdded,this,&TextCurve::disable);
        connect(output,&LogicalOutput::geometryChanged,this,&TextCurve::disable);
        connect(output,&LogicalOutput::scaleChanged,this,&TextCurve::disable);
        connect(output,&LogicalOutput::currentModeChanged,this,&TextCurve::disable);
        connect(effects,&EffectsHandler::screenLockingChanged,this,[this](bool locked){
            if (locked) flat();
            effects->addRepaintFull();
        });
        connect(Cursors::self(),&Cursors::positionChanged,this,&TextCurve::positionPointer);
        effects->addRepaintFull();
    }
    ~TextCurve() override {flat();}
    QString debug(const QString &) const override {
        return QStringLiteral("frames=%1 active=%2 pointer=%3 bytes=%4 passthrough=%5 captures=%6 filter=%7 detail=1")
            .arg(frames).arg(isActive()).arg(bool(pointer))
            .arg(texture ? texture->width()*texture->height()*(texture->internalFormat()==GL_RGBA8 ? 4 : 8) : 0).arg(passthrough).arg(captures).arg(cubic && cubic->isValid() ? QStringLiteral("cubic") : QStringLiteral("linear"));
    }
    int requestedEffectChainPosition() const override { return 5; }
    bool isActive() const override {
        return !broken && output && !effects->isScreenLocked();
    }
    bool blocksDirectScanout() const override { return isActive(); }
    void prePaintScreen(ScreenPrePaintData &data, std::chrono::milliseconds t) override {
        // ScreenShot2 and screencast views have a logical output but no
        // physical backend. Their dimensions may exactly match the glasses.
        offscreen = data.view && !data.view->backendOutput();
        if (offscreen && pointer) {
            // Respect the capture's native cursor inclusion/exclusion.
            bool include = data.view->shouldRenderItem(effects->scene()->cursorItem());
            pointer->setVisible(include);
            if (include) pointer->setPosition(effects->cursorPos());
        }
        if (!offscreen && data.screen==output && isActive()) {
            // Damage the whole output only on scheduled frames. Keep KWin's occlusion culling.
            data.paint |= output->geometry();
        }
        effects->prePaintScreen(data,t);
    }
    void postPaintScreen() override {
        effects->postPaintScreen();
        if (offscreen && pointer) {
            positionPointer();
            pointer->setVisible(true);
        }
        offscreen = false;
    }
    void paintScreen(const RenderTarget &target,const RenderViewport &vp,int mask,
                     const Region &region,LogicalOutput *screen) override {
        auto pass=[&]{effects->paintScreen(target,vp,mask,region,screen);};
        if (offscreen) { ++captures; return pass(); }
        if (!isActive() || screen!=output || !target.framebuffer()) return pass();
        const QSize size=vp.deviceSize();
        if (size.width()<2559 || size.width()>2561 || size.height()!=1080 ||
            !vp.renderOffset().isNull() || !vp.renderRect().topLeft().isNull() || !qFuzzyCompare(vp.scale(),output->scale())) {
            // KWin also paints the laptop replica using this logical output.
            // Its smaller target must not release the projected cursor and
            // restore a hardware cursor on the glasses on every frame.
            ++passthrough;
            return pass();
        }
        auto manager=ShaderManager::instance();
        if (!attempted) {
            attempted=true;
            if (epoxy_is_desktop_gl() && epoxy_gl_version() >= 31) {
                cubic=manager->generateCustomShader(ShaderTrait::MapTexture, {}, QByteArray(reconstruction));
            }
        }
        auto shader=cubic && cubic->isValid() ? cubic.get() : manager->shader(ShaderTrait::MapTexture);
        const GLenum format=target.colorDescription()==ColorDescription::sRGB ? GL_RGBA8 : GL_RGBA16F;
        if (!shader || !shader->isValid() || !ready(size,format)) {
            disable();
            return pass();
        }
        if (!pointer) {
            pointer=std::make_unique<CursorItem>(effects->scene()->overlayItem());
            positionPointer();
            effects->hideCursor();
        }
        RenderTarget intermediate(fbo.get(),target.colorDescription());
        RenderViewport src(vp.renderRect(),vp.scale(),intermediate,QPoint());
        GLFramebuffer::pushFramebuffer(fbo.get());
        effects->paintScreen(intermediate,src,mask,Region(vp.deviceRect()),screen);
        GLFramebuffer::popFramebuffer();
        glClearColor(0,0,0,1);
        glClear(GL_COLOR_BUFFER_BIT);
        ShaderBinder binder(shader);
        shader->setUniform(GLShader::Mat4Uniform::ModelViewProjectionMatrix,vp.projectionMatrix());
        texture->bind();
        mesh->render(GL_TRIANGLE_STRIP);
        texture->unbind();
        if (++frames==1) {
            qInfo()<<"URXR 1500R rendered"<<size<<format;
        }
    }
};
static bool supported() {
    if (effects->isEffectLoaded(QStringLiteral("urxradaptive"))) return false;
    if (effects->isEffectLoaded(QStringLiteral("urxrsharp"))) return false;
    if (effects->isEffectLoaded(QStringLiteral("urxrprojection"))) return false;
    if (effects->isEffectLoaded(QStringLiteral("urxrwidecurve"))) return false;
    if (effects->isEffectLoaded(QStringLiteral("urxrcurve"))) return false;
    if (!effects->isOpenGLCompositing() || effects->isScreenLocked() || effects->screens().size()!=1) return false;
    const auto out=effects->screens().front();
    if (!out || out->pixelSize()!=QSize(2560,1080)) return false;
    if (out->name().startsWith(QStringLiteral("Virtual-")) && qEnvironmentVariableIsSet("URXR_ISOLATED_TEST")) return true;
    return out->name().startsWith(QStringLiteral("DP-")) && out->model().contains(QStringLiteral("URXR ONE"))
        && out->refreshRate()==60000 && qFuzzyCompare(out->scale(),1.125);
}
KWIN_EFFECT_FACTORY_SUPPORTED_ENABLED(TextCurve,"curve.json",return supported();,return false;)
}
#include "curve.moc"
