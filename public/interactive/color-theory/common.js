/* 색 이론 글의 인터랙티브 위젯 공통 코드 */

// 색상(0~360), 채도(0~100), 명도(0~100) → [R, G, B] (0~255)
function hslToRgb(h, s, l) {
	const hue = ((h % 360) + 360) % 360;
	const sat = s / 100;
	const light = l / 100;
	const a = sat * Math.min(light, 1 - light);
	return [0, 8, 4].map((n) => {
		const k = (n + hue / 30) % 12;
		return Math.round(
			255 * (light - a * Math.max(-1, Math.min(k - 3, 9 - k, 1))),
		);
	});
}

function toHex(rgb) {
	return `#${rgb
		.map((v) => v.toString(16).padStart(2, "0"))
		.join("")
		.toUpperCase()}`;
}

// WCAG 상대 휘도. sRGB 값을 선형으로 바꾼 뒤 가중 평균한다.
function luminance(rgb) {
	const [r, g, b] = rgb.map((v) => {
		const c = v / 255;
		return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
	});
	return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}

function contrastRatio(a, b) {
	const la = luminance(a);
	const lb = luminance(b);
	return (Math.max(la, lb) + 0.05) / (Math.min(la, lb) + 0.05);
}

// 배경 위에서 대비가 더 큰 글자색을 고른다.
function readableOn(rgb) {
	const dark = [17, 17, 17];
	const light = [255, 255, 255];
	return contrastRatio(rgb, dark) >= contrastRatio(rgb, light)
		? toHex(dark)
		: toHex(light);
}

// 블로그의 라이트/다크 모드를 따라가고, iframe 높이를 내용에 맞춘다.
// 파일을 따로 열었을 때는 부모 문서가 없으므로 운영체제 설정을 따른다.
(function connectToBlog() {
	const root = document.documentElement;
	let host = null;
	try {
		host = window.frameElement;
	} catch {
		host = null;
	}
	if (!host) {
		const mq = matchMedia("(prefers-color-scheme: dark)");
		const apply = () => root.classList.toggle("dark", mq.matches);
		mq.addEventListener("change", apply);
		apply();
		return;
	}
	const parentRoot = host.ownerDocument.documentElement;
	const syncTheme = () =>
		root.classList.toggle("dark", parentRoot.classList.contains("dark"));
	new MutationObserver(syncTheme).observe(parentRoot, {
		attributes: true,
		attributeFilter: ["class"],
	});
	syncTheme();

	const syncHeight = () => {
		host.style.height = `${Math.ceil(document.body.getBoundingClientRect().height)}px`;
	};
	new ResizeObserver(syncHeight).observe(document.body);
	syncHeight();
})();
