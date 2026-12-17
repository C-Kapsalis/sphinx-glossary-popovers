(() => {
  const selector = ".sphinx-glossary-popover[data-open='true']";
  const wrapperSelector = ".sphinx-glossary-popover";
  const viewportPadding = 12;
  let lastPointerType = "";

  document.addEventListener(
    "pointerdown",
    (event) => {
      lastPointerType = event.pointerType;
    },
    true,
  );

  function close(wrapper, returnFocus = false) {
    wrapper.dataset.open = "false";
    wrapper.dataset.dismissed = "true";
    wrapper
      .querySelector(".sphinx-glossary-popover__trigger")
      ?.setAttribute("aria-expanded", "false");
    if (returnFocus) {
      wrapper.querySelector(".sphinx-glossary-popover__trigger")?.focus();
    }
  }

  function position(wrapper) {
    const tooltip = wrapper.querySelector(".sphinx-glossary-popover__tooltip");
    if (!tooltip) return;

    tooltip.style.setProperty("--sphinx-glossary-popover-shift", "0px");
    const bounds = tooltip.getBoundingClientRect();
    const viewportLeft = window.visualViewport?.offsetLeft ?? 0;
    const viewportRight =
      viewportLeft + (window.visualViewport?.width ?? window.innerWidth);
    let shift = 0;
    if (bounds.right > viewportRight - viewportPadding) {
      shift = viewportRight - viewportPadding - bounds.right;
    }
    if (bounds.left + shift < viewportLeft + viewportPadding) {
      shift += viewportLeft + viewportPadding - (bounds.left + shift);
    }
    tooltip.style.setProperty(
      "--sphinx-glossary-popover-shift",
      `${shift}px`,
    );
  }

  function positionVisible() {
    document
      .querySelectorAll(
        `${wrapperSelector}:hover, ${selector}`,
      )
      .forEach(position);
  }

  document.addEventListener("pointerover", (event) => {
    const wrapper = event.target.closest(wrapperSelector);
    if (wrapper) {
      delete wrapper.dataset.dismissed;
      requestAnimationFrame(() => position(wrapper));
    }
  });

  document.addEventListener("pointerout", (event) => {
    const wrapper = event.target.closest(wrapperSelector);
    if (
      wrapper &&
      event.pointerType !== "touch" &&
      !wrapper.contains(event.relatedTarget)
    ) {
      close(wrapper);
      delete wrapper.dataset.dismissed;
    }
  });

  document.addEventListener("click", (event) => {
    const trigger = event.target.closest(
      ".sphinx-glossary-popover__trigger",
    );
    if (trigger) {
      const supportsHover = window.matchMedia(
        "(hover: hover) and (pointer: fine)",
      ).matches;
      if (event.detail !== 0 && supportsHover && lastPointerType !== "touch") {
        return;
      }

      const wrapper = trigger.closest(wrapperSelector);
      const shouldOpen = wrapper.dataset.open !== "true";
      document.querySelectorAll(selector).forEach((openWrapper) => {
        if (openWrapper !== wrapper) close(openWrapper);
      });
      wrapper.dataset.open = String(shouldOpen);
      if (shouldOpen) {
        delete wrapper.dataset.dismissed;
      } else {
        wrapper.dataset.dismissed = "true";
      }
      trigger.setAttribute("aria-expanded", String(shouldOpen));
      if (shouldOpen) requestAnimationFrame(() => position(wrapper));
      return;
    }

    if (!event.target.closest(".sphinx-glossary-popover")) {
      document.querySelectorAll(selector).forEach((wrapper) => close(wrapper));
    }
  });

  document.addEventListener("keydown", (event) => {
    if (event.key !== "Escape") return;
    document.querySelectorAll(selector).forEach((wrapper) => close(wrapper, true));
  });

  window.addEventListener("resize", positionVisible);
  window.addEventListener("scroll", positionVisible, true);
})();
