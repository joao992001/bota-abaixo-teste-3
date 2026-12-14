shader_type canvas_item;
// Cor do jogador pintada na hora (art/src/personagens/quadros_arena.py): cada pose vem em 2 imagens,
// base (desenhada com a cor preta) e máscara (branca − preta). Qualquer cor = base + máscara × cor.
uniform sampler2D mascara : filter_linear;
uniform vec4 cor = vec4(1.0);

void fragment() {
	vec4 b = texture(TEXTURE, UV);
	vec3 m = texture(mascara, UV).rgb;
	COLOR = vec4(b.rgb + m * cor.rgb, b.a);
}
