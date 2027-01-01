// SPDX-License-Identifier: GPL-2.0-or-later
// Offscreen only. No Wayland, DRM modesets, KWin or desktop pixels.
#include <EGL/egl.h>
#include <EGL/eglext.h>
#define GL_GLEXT_PROTOTYPES 1
#include <GL/glcorearb.h>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <numbers>
#include <vector>
#include "reconstruction.h"
constexpr int W=2560,H=1080,N=512;
static void check(bool ok,const char *label) {
    if (!ok) {std::fprintf(stderr,"Failed: %s\n",label);std::exit(1);}
}
static GLuint shader(GLenum type,const char *source) {
    GLuint s=glCreateShader(type);
    glShaderSource(s,1,&source,nullptr);
    glCompileShader(s);
    GLint ok=0;
    glGetShaderiv(s,GL_COMPILE_STATUS,&ok);
    if (!ok) {
        char log[4096]={};
        glGetShaderInfoLog(s,sizeof(log),nullptr,log);
        std::fprintf(stderr,"%s\n",log);
    }
    check(ok,"shader compilation");
    return s;
}
static GLuint program(const char *fragment) {
    const char *vert=R"GLSL(#version 140
in vec4 xyuv;
out vec2 texcoord0;
void main() {
    gl_Position=vec4(xyuv.xy,0.0,1.0);
    texcoord0=xyuv.zw;
}
)GLSL";
    GLuint p=glCreateProgram();
    glAttachShader(p,shader(GL_VERTEX_SHADER,vert));
    glAttachShader(p,shader(GL_FRAGMENT_SHADER,fragment));
    glBindAttribLocation(p,0,"xyuv");
    glLinkProgram(p);
    GLint ok=0;
    glGetProgramiv(p,GL_LINK_STATUS,&ok);
    check(ok,"program link");
    return p;
}
int main() {
    EGLDisplay display=eglGetPlatformDisplay(EGL_PLATFORM_SURFACELESS_MESA,EGL_DEFAULT_DISPLAY,nullptr);
    check(display!=EGL_NO_DISPLAY && eglInitialize(display,nullptr,nullptr),"surfaceless EGL");
    check(eglBindAPI(EGL_OPENGL_API),"OpenGL API");
    EGLContext ctx=eglCreateContext(display,EGL_NO_CONFIG_KHR,EGL_NO_CONTEXT,nullptr);
    check(ctx!=EGL_NO_CONTEXT && eglMakeCurrent(display,EGL_NO_SURFACE,EGL_NO_SURFACE,ctx),"context");
    GLint major=0,minor=0;
    glGetIntegerv(GL_MAJOR_VERSION,&major); glGetIntegerv(GL_MINOR_VERSION,&minor);
    check(major*10+minor>=33,"OpenGL version");
    std::fprintf(stderr,"Renderer %s\n",glGetString(GL_RENDERER));
    const char *linear=R"GLSL(#version 140
uniform sampler2D sampler;
in vec2 texcoord0;
out vec4 fragColor;
void main(){fragColor=texture(sampler,texcoord0);}
)GLSL";
    GLuint programs[]={program(linear),program(reconstruction)};
    GLuint vao,buf,fbo,tex[2];
    glGenVertexArrays(1,&vao);
    glBindVertexArray(vao);
    glGenBuffers(1,&buf);
    glBindBuffer(GL_ARRAY_BUFFER,buf);
    std::array<std::array<float,4>,2*(N+1)> vertices;
    double b=35*std::numbers::pi/180,a=b-asin(sin(b)/3);
    for(int i=0;i<=N;i++){
        double u=double(i)/N,t=(2*u-1)*a;
        double scale=(1-1.5*(1-cos(a)))/(1-1.5*(1-cos(t)));
        for(int j=0;j<=1;j++){
            vertices[i*2+j]={float(sin(t)*scale/a),float((1-2*j)*scale),float(u),float(1-j)};
        }
    }
    glBufferData(GL_ARRAY_BUFFER,sizeof(vertices),vertices.data(),GL_STATIC_DRAW);
    glEnableVertexAttribArray(0);
    glVertexAttribPointer(0,4,GL_FLOAT,GL_FALSE,0,nullptr);
    glGenTextures(2,tex);
    glGenFramebuffers(1,&fbo);
    glBindFramebuffer(GL_FRAMEBUFFER,fbo);
    glBindTexture(GL_TEXTURE_2D,tex[1]);
    glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA16F,W,H,0,GL_RGBA,GL_FLOAT,nullptr);
    glFramebufferTexture2D(GL_FRAMEBUFFER,GL_COLOR_ATTACHMENT0,GL_TEXTURE_2D,tex[1],0);
    check(glCheckFramebufferStatus(GL_FRAMEBUFFER)==GL_FRAMEBUFFER_COMPLETE,"framebuffer");
    glBindTexture(GL_TEXTURE_2D,tex[0]);
    std::vector<float> pixels(W*H);
    check(std::fread(pixels.data(),sizeof(float),pixels.size(),stdin)==pixels.size(),"input");
    glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA16F,W,H,0,GL_RED,GL_FLOAT,pixels.data());
    glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_LINEAR);
    glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,GL_LINEAR);
    glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_WRAP_S,GL_CLAMP_TO_EDGE);
    glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_WRAP_T,GL_CLAMP_TO_EDGE);
    glViewport(0,0,W,H);
    glClear(GL_COLOR_BUFFER_BIT);
    GLuint q;
    glGenQueries(1,&q);
    for(int k=0;k<22;k++){
        int idx=(k/2+k)%2;
        glUseProgram(programs[idx]);
        glBeginQuery(GL_TIME_ELAPSED,q);
        glDrawArrays(GL_TRIANGLE_STRIP,0,vertices.size());
        glEndQuery(GL_TIME_ELAPSED);
        GLuint64 ns=0;
        glGetQueryObjectui64v(q,GL_QUERY_RESULT,&ns);
        if(k>=4)std::fprintf(stderr,"time %d %llu\n",idx,(unsigned long long)ns);
        if(k<2) {
            glReadPixels(0,0,W,H,GL_RED,GL_FLOAT,pixels.data());
            check(std::fwrite(pixels.data(),sizeof(float),pixels.size(),stdout)==pixels.size(),"output");
        }
        check(glGetError()==GL_NO_ERROR,"GPU processing");
    }
    eglMakeCurrent(display,EGL_NO_SURFACE,EGL_NO_SURFACE,EGL_NO_CONTEXT);
    eglDestroyContext(display,ctx);
    eglTerminate(display);
}
