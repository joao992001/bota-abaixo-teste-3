shader_type canvas_item;
// Borda de adesivo do design C (art/src/personagens/visual.py: filtro "adesivo") por cima do bicho INTEIRO montado em
// partes (game/arena/capivara_rig.gd, num CanvasGroup): borda creme de 'raio' px e sombra de tinta deslocada.
// efeito e clarao: os mesmos de bicho.gdshader (quem apanha: 1 = silhueta de tinta, 2 = desbotado). eco e opac: esquiva.
render_mode unshaded;
uniform sampler2D screen_texture : hint_screen_texture, repeat_disable, filter_linear;
uniform float raio = 2.0;            // px de tela
uniform vec2 sombra = vec2(0.5, 1.6);  // px de tela
uniform float sombra_op = 0.25;
uniform int efeito = 0;
uniform float clarao = 0.0;
uniform vec4 eco = vec4(0.0);        // eco da esquiva: o bicho inteiro nesta cor (alfa > 0 liga)
uniform float opac = 1.0;            // transparência do todo (corpo protegido na esquiva, eco sumindo)
uniform float corte = 2.0;           // Tchibum: some daqui para baixo (fração da altura da tela; > 1 = nada some)
const vec3 INK = vec3(0.1647, 0.1020, 0.1804);
const vec3 CREME = vec3(1.0, 0.98, 0.94);

float dilata(vec2 uv, vec2 px) {
	float a = textureLod(screen_texture, uv, 0.0).a;
	for (int i = 0; i < 12; i++) {
		float t = float(i) * 0.5236;
		vec2 d = vec2(cos(t), sin(t));
		a = max(a, textureLod(screen_texture, uv + d * raio * px, 0.0).a);
		a = max(a, textureLod(screen_texture, uv + d * raio * 0.5 * px, 0.0).a);
	}
	return a;
}

void fragment() {
	vec2 px = SCREEN_PIXEL_SIZE;
	vec4 c = textureLod(screen_texture, SCREEN_UV, 0.0);
	if (c.a > 0.0001) {
		c.rgb /= c.a;
	}
	vec3 rgb = c.rgb;
	if (efeito == 1) {
		rgb = INK;
	} else if (efeito == 2) {
		float l = dot(rgb, vec3(0.2126, 0.7152, 0.0722));
		rgb = mix(vec3(l), rgb, 0.35) * 0.8 + 0.2;
	}
	rgb = mix(rgb, CREME, clarao);
	if (eco.a > 0.0) {
		rgb = eco.rgb;
	}
	float borda = dilata(SCREEN_UV, px);
	float som = dilata(SCREEN_UV - sombra * px, px) * sombra_op;
	// por cima: corpo sobre a borda sobre a sombra
	vec4 o = vec4(INK, som);
	o = vec4(mix(o.rgb, CREME, borda), borda + o.a * (1.0 - borda));
	o = vec4(mix(o.rgb, rgb, c.a), c.a + o.a * (1.0 - c.a));
	COLOR = vec4(o.rgb, o.a * opac);
	if (SCREEN_UV.y > corte) {
		COLOR.a = 0.0;
	}
}
