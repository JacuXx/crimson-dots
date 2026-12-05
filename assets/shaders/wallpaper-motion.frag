#version 440
layout(location = 0) in vec2 qt_TexCoord0;
layout(location = 0) out vec4 fragColor;
layout(std140, binding = 0) uniform buf {
    mat4 qt_Matrix;
    float qt_Opacity;
    float animationTime;
    float strength;
};
layout(binding = 1) uniform sampler2D source;
void main() {
    float phase = animationTime * 0.5235987756; // Un ciclo suave cada 12 segundos.
    float amount = clamp(strength, 0.0, 1.0);
    float zoom = 1.0 + amount * (0.018 + 0.005 * sin(phase));
    vec2 drift = amount * vec2(0.003 * sin(phase), 0.002 * cos(phase));
    vec2 uv = (qt_TexCoord0 - 0.5) / zoom + 0.5 + drift;
    vec4 original = texture(source, uv);
    float red = smoothstep(0.05, 0.25, original.r - max(original.g, original.b));
    float pulse = 1.0 + red * amount * 0.16 * sin(phase);
    fragColor = vec4(clamp(original.rgb * pulse, 0.0, original.a), original.a) * qt_Opacity;
}
