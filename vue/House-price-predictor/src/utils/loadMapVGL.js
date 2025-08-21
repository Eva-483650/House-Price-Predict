export function loadMapVGL() {
  return new Promise((resolve, reject) => {
    if (window.mapvgl) {
      resolve(window.mapvgl);
      return;
    }

    const script = document.createElement("script");
    script.src = "https://cdn.jsdelivr.net/npm/mapvgl@1.0.0-beta.147/dist/mapvgl.min.js"; // ✅ 替换链接
    script.onload = () => resolve(window.mapvgl);
    script.onerror = () => reject(new Error("MapVGL 脚本加载失败"));
    document.head.appendChild(script);
  });
}
