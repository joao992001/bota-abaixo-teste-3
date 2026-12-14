shader_type canvas_item;
// Cor do jogador pintada na hora (art/src/personagens/quadros_arena.py): cada pose vem em 2 imagens,
// base (desenhada com a cor preta) e máscara (branca − preta). Qualquer cor = base + máscara × cor.
// efeito (quem apanha, LOOK C dos vídeos, art/src/personagens/visual.py): 1 = silhueta de tinta com borda creme
// (o quadro do impacto); 2 = desbotado (saturação 0,35 e 0,8x + 0,2) com borda creme.
uniform sampler2D mascara : filter_linear;
uniform vec4 cor = vec4(1.0);
uniform int efeito = 0;
uniform float clarao = 0.0;   // J1: clarão creme no tick do impacto (0..1)
const vec3 INK = vec3(0.1647, 0.1020, 0.1804);
const vec3 CREME = vec3(1.0, 0.98, 0.94);

void fragment() {
	vec4 b = texture(TEXTURE, UV);
	vec3 m = texture(mascara, UV).rgb;
	vec3 c = b.rgb + m * cor.rgb;
	float mi = 1.0;    // miolo: alfa mínimo a 2 px (o que não é miolo vira a borda creme)
	if (efeito > 0) {
		vec2 px = TEXTURE_PIXEL_SIZE * 2.0;
		mi = min(min(texture(TEXTURE, UV + vec2(px.x, 0.0)).a, texture(TEXTURE, UV - vec2(px.x, 0.0)).a),
			min(texture(TEXTURE, UV + vec2(0.0, px.y)).a, texture(TEXTURE, UV - vec2(0.0, px.y)).a));
		mi = smoothstep(0.4, 0.9, mi);
	}
	if (efeito == 1) {
		c = mix(CREME, INK, mi);
	} else if (efeito == 2) {
		float l = dot(c, vec3(0.2126, 0.7152, 0.0722));
		c = mix(vec3(l), c, 0.35) * 0.8 + 0.2;
		c = mix(CREME, c, mi);
	}
	c = mix(c, CREME, clarao);
	COLOR = vec4(c, b.a);
}
