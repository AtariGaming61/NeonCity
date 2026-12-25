
precision highp float;
attribute vec3 pos,normal,color;
attribute float material;
uniform vec3 eye,right,up,forward;
uniform vec2 lens;
varying vec3 p,n,c;
varying float m,depth;
void main(){
 vec3 d=pos-eye;
 float z=dot(d,forward);
 gl_Position=vec4(dot(d,right)*lens.x,dot(d,up)*lens.y,z*1.0004-.16,z);
 p=pos;n=normal;c=color;m=material;depth=z;
}
