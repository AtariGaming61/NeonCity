
precision highp float;
attribute vec3 pos;
uniform vec3 shadeCenter,shadeSide,shadeUp,shadeForward;
void main(){
 vec3 q=pos-shadeCenter;
 gl_Position=vec4(dot(q,shadeSide)/80.0,dot(q,shadeUp)/80.0,dot(q,shadeForward)/110.0,1.0);
}
