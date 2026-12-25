
precision highp float;
uniform vec3 eye;
uniform vec3 sunDirection,sunColor,skyAmbient,groundAmbient;
uniform vec3 gridOutage;
uniform float sunStrength,nightAmount,waterTime,detailLevel,weatherFog,rainAmount;
varying vec3 p,n,c;
varying float m,depth;
const float PI=3.14159265359;
float grain(vec2 q){
 vec3 a=fract(vec3(q.xyx)*.1031);
 a+=dot(a,a.yzx+33.33);
 return fract((a.x+a.y)*a.z);
}
vec3 toLinear(vec3 s){
 return mix(s/12.92,pow((s+.055)/1.055,vec3(2.4)),step(vec3(.04045),s));
}
vec3 toSRGB(vec3 l){
 l=max(l,vec3(0.0));
 return mix(l*12.92,1.055*pow(l,vec3(1.0/2.4))-.055,step(vec3(.0031308),l));
}
float distributionGGX(vec3 N,vec3 H,float roughness){
 float a=roughness*roughness;
 float a2=a*a;
 float NdotH=max(dot(N,H),0.0);
 float NdotH2=NdotH*NdotH;
 float denom=NdotH2*(a2-1.0)+1.0;
 return a2/max(PI*denom*denom,.0001);
}
float geometrySchlickGGX(float NdotV,float roughness){
 float r=roughness+1.0;
 float k=(r*r)/8.0;
 return NdotV/max(NdotV*(1.0-k)+k,.0001);
}
float geometrySmith(vec3 N,vec3 V,vec3 L,float roughness){
 return geometrySchlickGGX(max(dot(N,V),0.0),roughness)*
        geometrySchlickGGX(max(dot(N,L),0.0),roughness);
}
vec3 fresnelSchlick(float cosTheta,vec3 F0){
 return F0+(1.0-F0)*pow(1.0-clamp(cosTheta,0.0,1.0),5.0);
}
vec3 acesToneMap(vec3 x){
 return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.0,1.0);
}

uniform vec3 shadeCenter,shadeSide,shadeUp,shadeForward;
uniform float shadeEnabled,shadePixel;
uniform sampler2D shadeTexture;
float shadeTap(vec2 uv,float compareDepth){
 vec2 pair=texture2D(shadeTexture,uv).rg;
 float stored=dot(pair,vec2(65280.0,255.0))/65534.0;
 return step(compareDepth,stored);
}
float daylightShade(vec3 world,vec3 surfaceNormal){
 if(shadeEnabled<.5||nightAmount>.93) return 1.0;
 vec3 r=world-shadeCenter;
 vec2 uv=vec2(dot(r,shadeSide),dot(r,shadeUp))/160.0+.5;
 if(min(uv.x,uv.y)<.013||max(uv.x,uv.y)>.987) return 1.0;
 float bias=mix(.0024,.00060,abs(dot(surfaceNormal,shadeForward)));
 float current=dot(r,shadeForward)/220.0+.5-bias;
 vec2 k=vec2(shadePixel,0.0);
 float light=shadeTap(uv,current);
 if(depth<54.0&&detailLevel>1.08){
   vec2 d=vec2(shadePixel,shadePixel);
   light=(light+shadeTap(uv+k,current)+shadeTap(uv-k,current)+
          shadeTap(uv+k.yx,current)+shadeTap(uv-k.yx,current)+
          shadeTap(uv+d,current)+shadeTap(uv-d,current)+
          shadeTap(uv+vec2(d.x,-d.y),current)+shadeTap(uv+vec2(-d.x,d.y),current))*.111111;
 }else if(depth<64.0&&detailLevel>.72){
   light=(light+shadeTap(uv+k,current)+shadeTap(uv-k,current)+
          shadeTap(uv+k.yx,current)+shadeTap(uv-k.yx,current))*.2;
 }else{
   light=(light+shadeTap(uv+k,current)+shadeTap(uv-k,current))*.33333;
 }
 float edge=smoothstep(.39,.485,max(abs(uv.x-.5),abs(uv.y-.5)));
 return mix(light,1.0,max(nightAmount,edge));
}

void main(){
 // Soft world-space overlay materials: radial contact shadows and forward headlight pools.
 float gridPower=1.0-gridOutage.z*(1.0-smoothstep(32.0,52.0,distance(p.xz,gridOutage.xy)));
 if(m>9.70){
   vec2 uv=clamp(c.rg,vec2(0.0),vec2(1.0));
   float alpha=0.0;
   vec3 effectColor=vec3(.018,.024,.032);
   if(m<9.80){
     float radial=length((uv-.5)*2.0);
     alpha=(1.0-smoothstep(.48,1.0,radial))*c.b;
   }else{
     float across=abs((uv.x-.5)*2.0);
     float sideFade=1.0-smoothstep(.70,1.0,across);
     float nearFade=smoothstep(0.0,.055,uv.y);
     float farFade=1.0-smoothstep(.42,1.0,uv.y);
     alpha=sideFade*nearFade*farFade*c.b;
     effectColor=vec3(1.0,.79,.48);
   }
   gl_FragColor=vec4(effectColor,alpha);
   return;
 }
 vec3 nrm=normalize(n);
 vec3 base=c;

 // Yüzeye göre hafif prosedürel kaplama: asfalt, beton ve taşta mikro doku.
 if(m>.5&&m<1.5){
   float fineDetail=.5;
   if(depth<78.0&&detailLevel>.62) fineDetail=mix(grain(floor(p.xz*38.0)),.5,smoothstep(26.0,78.0,depth));
   float patches=grain(floor(p.xz*.47));
   base*=.77+.29*fineDetail+.12*patches;
   if(nrm.y>.82){
     vec2 square=fract(p.xz*.21);
     float joint=step(.013,min(square.x,square.y));
     base*=mix(.90,1.0,joint);
   }
 }
 if(m>1.5&&m<2.5){
   vec2 uv=(abs(nrm.x)>.5?p.zy:p.xy)/vec2(.75,.31);
   uv.x+=mod(floor(uv.y),2.0)*.5;
   vec2 f=fract(uv);
   float joint=smoothstep(.014,.054,min(min(f.x,1.0-f.x),min(f.y,1.0-f.y)));
   float stoneNoise=.94+.12*grain(floor(uv*2.0));
   base=mix(base*.53+vec3(.10),base*stoneNoise,joint);
   // Repeated façade windows: dark reflective glass by day, selectively warm at night.
   if(abs(nrm.y)<.34&&p.y>3.0){
     vec2 facade=abs(nrm.x)>.5?vec2(p.z,p.y):vec2(p.x,p.y);
     vec2 cell=floor(facade*vec2(.235,.30));
     vec2 local=fract(facade*vec2(.235,.30));
     float pane=step(.13,local.x)*step(local.x,.87)*step(.10,local.y)*step(local.y,.90);
     float litWindow=step(.48,grain(cell+vec2(37.1,11.8)));
     vec3 dayGlass=mix(base,vec3(.20,.32,.40),.38);
     vec3 warmGlass=vec3(1.0,.59,.28)*(.82+.18*sin(waterTime*1.1+cell.x+cell.y));
     vec3 windowColor=mix(dayGlass,warmGlass,nightAmount*litWindow*gridPower);
     base=mix(base,windowColor,pane*.84);
   }
 }
 if(m>2.5&&m<3.5){
   float shine=pow(1.0-abs(dot(normalize(eye-p),nrm)),2.0);
   base=mix(base,vec3(.62,.76,.85),.14+.48*shine);
 }
 // Deniz yüzeyinde dalga normali ve Fresnel yansıması.
 bool waterSurface=(m>2.5&&m<3.5&&p.y<-.3);
 if(waterSurface){
   float rolling=sin(p.x*.41+p.z*.28+waterTime*.93);
   float shortWave=sin(p.x*1.65+p.z*.85+waterTime*2.7)*sin(p.z*2.3-p.x*.5-waterTime*1.8);
   float ripples=rolling*.33+shortWave*.67;
   nrm=normalize(nrm+vec3(ripples*.14,0.0,shortWave*.16));
   base=mix(base*.56,vec3(.50,.69,.79),.24+ripples*.12);
 }

 vec3 albedo=toLinear(clamp(base,0.0,1.0));
 if(m>4.5&&m<7.5){
   // Lamba ve neon parçaları: çevre aydınlatması etkisi veren emisyon.
   float pulse=.96+.04*sin(waterTime*2.1+p.x*.17+p.z*.13);
   vec3 emission=albedo*(1.52*pulse);
   float hazeGlow=pow(max(albedo.r,max(albedo.g,albedo.b)),2.0)*.16;
   vec3 glow=mix(albedo*.16,emission+vec3(1.0,.66,.34)*hazeGlow,gridPower);
   float haze=1.0-exp(-max(0.0,depth-35.0)*(.0028+weatherFog*.015));
   vec3 air=mix(mix(vec3(.68,.77,.84),vec3(.10,.15,.27),nightAmount),vec3(.54,.63,.70),weatherFog*.78);
   gl_FragColor=vec4(toSRGB(mix(glow,air,haze)),1.0);
   return;
 }

 // Prosedürel PBR parametreleri: kaplama türüne göre pürüzlülük ve metalik oran.
 float roughness=.68;
 float metallic=.04;
 if(m<.5){roughness=.58;metallic=.025;}
 else if(m<1.5){roughness=mix(.88,.43,rainAmount);metallic=.025;}
 else if(m<2.5){roughness=.79;metallic=.035;}
 else if(m<3.5){roughness=waterSurface?.075:.19;metallic=waterSurface?.20:.12;}
 else {roughness=.57;metallic=.08;}
 roughness=clamp(roughness+(grain(floor(p.xz*17.0))-.5)*.035,.045,.96);

 float shadow=daylightShade(p,nrm);
 vec3 N=normalize(nrm);
 vec3 V=normalize(eye-p);
 vec3 L=normalize(sunDirection);
 vec3 H=normalize(V+L);
 float NdotL=max(dot(N,L),0.0);
 float NdotV=max(dot(N,V),.001);
 float NdotH=max(dot(N,H),0.0);
 float VdotH=max(dot(V,H),0.0);
 vec3 F0=mix(vec3(.04),albedo,metallic);
 vec3 F=fresnelSchlick(VdotH,F0);
 float D=distributionGGX(N,H,roughness);
 float G=geometrySmith(N,V,L,roughness);
 vec3 specular=(D*G*F)/max(4.0*NdotV*max(NdotL,.001),.001);
 vec3 kD=(vec3(1.0)-F)*(1.0-metallic);
 vec3 radiance=sunColor*sunStrength;
 vec3 direct=(kD*albedo/PI+specular)*radiance*NdotL*mix(.58,1.0,shadow);

 // Gökyüzü/zemin yarımküre ışığı ve yumuşak temas kararması.
 float hemi=clamp(N.y*.5+.5,0.0,1.0);
 vec3 ambientColor=mix(groundAmbient,skyAmbient,hemi);
 float contactAO=1.0;
 if(N.y>.78) contactAO=mix(.91,1.0,smoothstep(.04,3.2,p.y));
 else contactAO=mix(.94,1.0,smoothstep(.0,2.4,p.y));
 float materialAO=1.0-(1.0-grain(floor(p.xz*2.3)))*.035;
 vec3 ambient=albedo*(1.0-metallic)*ambientColor*contactAO*materialAO;
 vec3 lit=ambient+direct+albedo*vec3(.012,.015,.021);

 // Repeated warm light pools suggest street lamps without adding per-lamp geometry.
 if(m>.5&&m<1.5&&nightAmount>.18&&N.y>.72){
   vec2 streetCell=mod(p.xz+13.5,27.0)-13.5;
   float streetPool=exp(-dot(streetCell,streetCell)*.060);
   lit+=vec3(1.0,.53,.27)*streetPool*nightAmount*.205*gridPower;
 }
 // Yağmur asfaltı ıslatır; düşük pürüzlülük yansımayı güçlendirir.
 if(rainAmount>.05&&m>.5&&m<1.5&&N.y>.72){
   float wet=rainAmount*(.14+.16*grain(floor(p.xz*4.0)));
   float wetFresnel=pow(1.0-max(0.0,dot(N,V)),3.0);
   float puddle=step(.56,grain(floor(p.xz*1.35+vec2(7.0,19.0))));
   vec3 reflectedRoad=mix(vec3(.23,.31,.39),vec3(.10,.17,.27),nightAmount);
   lit+=vec3(.075,.098,.125)*wet*(.42+wetFresnel);
   lit=mix(lit,reflectedRoad,clamp(wet*puddle*.34,0.0,.20));
 }

 // Cam ve su yüzeylerinde çevre yansıması.
 if(m>2.5&&m<3.5){
   float facing=1.0-abs(dot(V,N));
   float fresnel=pow(clamp(facing,0.0,1.0),5.0);
   vec3 reflectedSky=mix(vec3(.43,.62,.75),vec3(.19,.29,.46),nightAmount);
   float reflectAmount=waterSurface?(.18+fresnel*.58):(.08+fresnel*.52);
   lit=mix(lit,reflectedSky,clamp(reflectAmount,0.0,.78));
   if(waterSurface){
     float sparkle=pow(max(0.0,dot(N,normalize(V+L))),42.0);
     lit+=sparkle*sunStrength*vec3(.13,.17,.20);
     float streak=pow(max(0.0,sin(p.x*1.5+sin(p.z*.9+waterTime*1.7))),14.0);
     vec3 hue=mod(floor(p.x/27.0),2.0)<1.0?vec3(1.0,.2,.7):vec3(.2,.95,.9);
     lit+=hue*streak*nightAmount*.4*(.6+.4*sin(p.z*3.0+waterTime*2.5));
     float shore=smoothstep(2.4,.0,9.0-abs(p.z));
     float foam=shore*smoothstep(.25,.8,sin(p.x*2.3+waterTime*1.4)*sin(abs(p.z)*5.0-waterTime*3.0)+shore*.45);
     lit=mix(lit,vec3(.92,.95,.96)*(1.0-.55*nightAmount),foam*.85);
   }
 }

 // Deterministic, sparse warm windows on vertical glass facades at night.
 if(!waterSurface&&m>2.5&&m<3.5&&nightAmount>.18&&abs(nrm.y)<.34&&p.y>2.0){
   vec2 facade=abs(nrm.x)>.5?vec2(p.z,p.y):vec2(p.x,p.y);
   vec2 windowCell=floor(facade*vec2(.52,.72));
   vec2 windowLocal=fract(facade*vec2(.52,.72));
   float pane=step(.12,windowLocal.x)*step(windowLocal.x,.86)*step(.10,windowLocal.y)*step(windowLocal.y,.88);
   float windowOn=step(.61,grain(windowCell+vec2(19.7,43.1)));
   lit+=vec3(1.0,.62,.31)*pane*windowOn*nightAmount*.27*gridPower;
 }

 // İç mekân malzemelerinin mevcut sıcak ışık görünümü korunur.
 if(m>7.5){
   float pool=.71+.22*max(0.0,N.y)+.10*max(0.0,-N.y);
   lit=albedo*pool*vec3(1.02,1.0,.94)+vec3(.012,.016,.018);
   if(m>8.5&&N.y>.8){
     vec2 tile=fract(p.xz*1.36);
     float joint=min(min(tile.x,1.0-tile.x),min(tile.y,1.0-tile.y));
     lit*=mix(.71,1.0,smoothstep(.011,.026,joint));
   }
 }

 float haze=1.0-exp(-max(0.0,depth-28.0)*(.0029+.0015*nightAmount+weatherFog*.020));
 vec3 air=mix(mix(vec3(.70,.79,.86),vec3(.10,.15,.28),nightAmount),vec3(.55,.65,.72),weatherFog*.80);
 air=mix(air,vec3(.93,.55,.36),nightAmount*(1.0-nightAmount)*2.4);
 vec3 graded=mix(lit,air,haze);
 vec3 mapped=acesToneMap(graded*1.22);
 mapped=toSRGB(mapped);
 float film=(grain(gl_FragCoord.xy+waterTime*60.0)-.5)*.004;
 mapped=clamp(mapped+film,0.0,1.0);
 gl_FragColor=vec4(mapped,1.0);
}
