// Grid-governed GLSL fragment starter for OpenThreeJS Harness (Noir High Contrast)
#version 300 es
precision highp float;
uniform vec2 u_resolution;
uniform float u_time;
out vec4 fragColor;
void main() {
    vec2 uv = gl_FragCoord.xy / max(u_resolution, vec2(1.0));
    vec3 col = mix(vec3(0.06, 0.11, 0.19), vec3(0.92, 0.54, 0.24), uv.y);
    fragColor = vec4(col, 1.0);
}
