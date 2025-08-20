export function loadBMapGL(ak) {
  return new Promise((resolve, reject) => {
    if (window.BMapGL) {
      resolve(window.BMapGL);
      return;
    }

    window.initBMapGL = () => {
      resolve(window.BMapGL);
    };

    const script = document.createElement("script");
    script.src = `https://api.map.baidu.com/api?v=1.0&type=webgl&ak=${ak}&callback=initBMapGL`;
    script.onerror = reject;
    document.head.appendChild(script);
  });
}
