shader_type canvas_item;
// Capivara em partes SEM CanvasGroup (2026-12-18): o CanvasGroup com screen_texture copiava a tela inteira a cada
// capivara, a cada quadro — no modo Compatibility da Godot isso travava a arena em placa de vídeo comum.
// modo 0 = corpo (efeitos de quem apanha, clarão, eco da esquiva, transparência, corte da água);
// modo 1 = silhueta numa cor só (borda creme e sombra do adesivo, desenhadas por baixo do corpo).
render_mode unshaded;
uniform int modo = 0;
uniform vec4 cor_sil = vec4(1.0);
uniform int efeito = 0;
uniform float clarao = 0.0;
uniform vec4 eco = vec4(0.0);
uniform float opac = 1.0;
uniform float corte = 2.0;
const vec3 INK = vec3(0.1647, 0.1020, 0.1804);
const vec3 CREME = vec3(1.0, 0.98, 0.94);

void fragment() {
	vec4 c = COLOR;   // na Godot 4 o COLOR do fragment já vem com a textura
	if (modo == 1) {
		COLOR = vec4(cor_sil.rgb, c.a * cor_sil.a * opac);
	} else {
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
		COLOR = vec4(rgb, c.a * opac);
	}
	if (SCREEN_UV.y > corte) {
		COLOR.a = 0.0;
	}
}
