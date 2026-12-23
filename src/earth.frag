#version 300 es
precision highp float;
uniform vec4 viewport;
uniform vec2 rotation;
uniform sampler2D terrain;
uniform sampler2D regions;
uniform bool political;
uniform bool grid;
out vec4 pixel;
const float PI=3.14159265359;

void main() {
  vec2 p=(gl_FragCoord.xy-viewport.xy)/viewport.z;
  float r=length(p);
  float edge=(1.0-r)*viewport.z;
  if (edge < -1.0) discard;
  // Orthographic ray / unit sphere intersection followed by inverse view rotation.
  float z=sqrt(max(0.,1.-dot(p,p)));
  float c=cos(rotation.y), s=sin(rotation.y);
  float lon=atan(p.x, c*z - s*p.y)+rotation.x;
  float lat=asin(clamp(c*p.y + s*z,-1.,1.));
  vec2 uv=vec2(0.5+lon/(2.*PI), 0.5-lat/PI);
  vec3 relief=texture(terrain,uv).rgb;
  vec3 col=relief;
  if(political){
    vec4 ink=texture(regions,uv);
    float light=dot(relief,vec3(.28,.57,.15));
    float land=smoothstep(-.06,.06,relief.r-relief.b);
    vec3 tint=ink.rgb*(0.48+0.8*light) + (light-0.59)*0.44;
    col=mix(relief, tint, ink.a*mix(0.4,0.94,land));
  }
  if(grid){
    vec2 ll=vec2(lon,lat)*180./PI;
    vec2 lines=abs(fract(ll/15.+.5)-.5)*15./max(fwidth(ll),vec2(.00001));
    float mask=1.-smoothstep(.0,1.,min(lines.x, lines.y));
    col=mix(col,vec3(.76,.86,.94),mask*.19);
  }
  vec3 normal=vec3(p,z);
  float light=dot(normal,normalize(vec3(-.35,.52,.89)));
  col*=.73+.39*light;
  col=mix(col,vec3(.04,.12,.23),.44*pow(1.-z,2.8));
  col+=vec3(.19,.42,.77)*pow(1.-z,4.)*(.85+.3*light);
  col+=vec3(.38,.57,.75)*exp(-max(edge,0.)/(1.6*viewport.w));
  pixel=vec4(col,smoothstep(-.65,.65,edge));
}
