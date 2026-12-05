#version 440
layout(location = 0) in vec2 qt_TexCoord0;
layout(location = 0) out vec4 fragColor;
layout(std140, binding = 0) uniform buf {
    mat4 qt_Matrix;
    float qt_Opacity;
    vec4 topColour;
    vec4 bottomColour;
};
layout(binding = 1) uniform sampler2D source;
void main() {
    vec4 original = texture(source, qt_TexCoord0);
    float fade = smoothstep(0.04, 1.0, qt_TexCoord0.y);
    vec3 tint = mix(topColour.rgb, bottomColour.rgb, fade);
    fragColor = vec4(tint * original.a, original.a) * qt_Opacity;
}
