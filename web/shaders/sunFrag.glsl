
precision highp float;
void main(){
 float value=floor(clamp(gl_FragCoord.z,0.0,1.0)*65534.0);
 gl_FragColor=vec4(floor(value/256.0)/255.0,mod(value,256.0)/255.0,0.0,1.0);
}
