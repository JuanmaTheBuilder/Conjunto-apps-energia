// Dibuja la navegación, la portada y las páginas de proyecto a partir de window.PROYECTOS.
(function () {
  const proyectos = window.PROYECTOS || [];
  const actual = document.body.dataset.proyecto || "inicio";

  const el = (tag, attrs = {}, ...hijos) => {
    const nodo = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (k === "class") nodo.className = v;
      else if (k === "text") nodo.textContent = v;
      else nodo.setAttribute(k, v);
    }
    hijos.flat().forEach((h) => h && nodo.append(h));
    return nodo;
  };

  const urlEmbebida = (app) => {
    const u = new URL(app);
    u.searchParams.set("embed", "true");
    return u.toString();
  };

  // ---------- Navegación ----------
  function navegacion() {
    const enlaces = proyectos.map((p) =>
      el("a", {
        href: `/${p.id}`,
        class: p.id === actual ? "activo" : "",
        ...(p.id === actual ? { "aria-current": "page" } : {}),
      },
      el("span", { class: "nav-paso", text: p.paso }),
      el("span", { text: p.corto }))
    );
    return el("header", { class: "barra" },
      el("div", { class: "barra-interior" },
        el("a", { href: "/", class: "marca" },
          el("span", { class: "marca-sol", "aria-hidden": "true" }),
          el("span", { text: "Energía en Colombia" })),
        el("nav", { "aria-label": "Proyectos" }, enlaces)));
  }

  function cifras(p) {
    return el("ul", { class: "cifras" },
      p.cifras.map((c) => el("li", {},
        el("strong", { text: c.valor }),
        el("span", { text: c.texto }))));
  }

  function aviso(p) {
    return el("p", { class: p.simulado ? "aviso aviso-simulado" : "aviso aviso-real" },
      el("strong", { text: p.simulado ? "Datos simulados · " : "Datos reales · " }),
      p.datos);
  }

  // ---------- Portada ----------
  function portada() {
    const tarjetas = proyectos.map((p) =>
      el("a", { href: `/${p.id}`, class: "tarjeta" },
        el("span", { class: "tarjeta-paso", text: p.paso }),
        el("h2", { text: p.titulo }),
        el("p", { class: "pregunta", text: p.pregunta }),
        el("p", { text: p.resumen }),
        cifras(p),
        el("span", { class: "tarjeta-ir", text: "Abrir proyecto →" })));

    return el("main", { class: "contenedor" },
      el("section", { class: "hero" },
        el("p", { class: "antetitulo", text: "Portafolio de proyectos de energía" }),
        el("h1", { text: "Del sistema eléctrico del país a una sola planta solar" }),
        el("p", { class: "hero-texto",
          text: "Tres proyectos conectados: primero se mira la matriz energética de Colombia con datos reales; después se pronostica cuánto producirá una planta solar; por último se detecta si esa planta está fallando." })),
      el("section", { class: "tarjetas", "aria-label": "Proyectos" }, tarjetas));
  }

  // ---------- Página de proyecto ----------
  function paginaProyecto(p) {
    const i = proyectos.indexOf(p);
    const siguiente = proyectos[(i + 1) % proyectos.length];

    const acciones = el("div", { class: "acciones" },
      p.app ? el("a", { class: "boton", href: p.app, target: "_blank", rel: "noopener", text: "Abrir en pestaña nueva ↗" }) : null,
      el("a", { class: "boton boton-sec", href: p.repo, target: "_blank", rel: "noopener", text: "Ver código en GitHub" }));

    let visor;
    if (p.app) {
      const marco = el("iframe", {
        src: urlEmbebida(p.app),
        title: `Aplicación: ${p.titulo}`,
        loading: "lazy",
        allow: "clipboard-write",
      });
      const cargando = el("div", { class: "cargando" },
        el("span", { class: "spinner", "aria-hidden": "true" }),
        el("p", { text: "Cargando la aplicación… Si estaba dormida, Streamlit tarda unos 30 segundos en despertarla." }));
      marco.addEventListener("load", () => cargando.remove());
      visor = el("div", { class: "visor" }, cargando, marco);
    } else {
      visor = el("div", { class: "visor visor-vacio" },
        el("p", { text: "Esta aplicación aún no está desplegada en Streamlit Community Cloud." }),
        el("p", { class: "pequeno", text: "Cuando lo esté, pega su URL en assets/proyectos.js (campo «app»)." }));
    }

    document.title = `${p.titulo} · Energía en Colombia`;

    return el("main", { class: "contenedor" },
      el("section", { class: "cabecera" },
        el("div", {},
          el("p", { class: "antetitulo", text: `Proyecto ${p.paso} de ${String(proyectos.length).padStart(2, "0")}` }),
          el("h1", { text: p.titulo }),
          el("p", { class: "pregunta", text: p.pregunta }),
          el("p", { text: p.resumen }),
          aviso(p),
          acciones),
        el("aside", { class: "como" },
          el("h2", { text: "Cómo funciona" }),
          el("ol", {}, p.pasos.map((s) => el("li", { text: s }))),
          el("ul", { class: "etiquetas", "aria-label": "Tecnologías" },
            p.tecnologia.map((t) => el("li", { text: t }))))),
      cifras(p),
      el("section", { "aria-label": "Aplicación interactiva" }, visor),
      el("a", { class: "siguiente", href: `/${siguiente.id}` },
        el("span", { text: i + 1 < proyectos.length ? "Siguiente proyecto" : "Volver al primero" }),
        el("strong", { text: `${siguiente.paso} · ${siguiente.titulo} →` })));
  }

  const pie = () => el("footer", { class: "pie" },
    el("p", { text: "Proyectos educativos. Las apps interactivas corren en Streamlit Community Cloud y se muestran embebidas." }));

  const p = proyectos.find((x) => x.id === actual);
  document.body.append(navegacion(), p ? paginaProyecto(p) : portada(), pie());
})();
