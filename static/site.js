const wechatButton = document.querySelector("[data-wechat]");
const copyStatus = document.querySelector("#wechat-status");
let statusTimer;

async function copyText(text) {
  if (navigator.clipboard && window.isSecureContext) {
    await navigator.clipboard.writeText(text);
    return;
  }

  const input = document.createElement("textarea");
  input.value = text;
  input.setAttribute("readonly", "");
  input.style.position = "fixed";
  input.style.opacity = "0";
  document.body.appendChild(input);
  input.select();
  const copied = document.execCommand("copy");
  input.remove();
  if (!copied) throw new Error("Copy command failed");
}

if (wechatButton && copyStatus) {
  wechatButton.addEventListener("click", async () => {
    clearTimeout(statusTimer);
    try {
      await copyText(wechatButton.dataset.wechat);
      copyStatus.textContent = "Copied to clipboard";
      copyStatus.classList.add("copy-toast--visible");
    } catch {
      copyStatus.textContent = `WeChat: ${wechatButton.dataset.wechat}`;
      copyStatus.classList.add("copy-toast--visible");
    }
    statusTimer = setTimeout(() => {
      copyStatus.classList.remove("copy-toast--visible");
      copyStatus.textContent = "";
    }, 2200);
  });
}

function startPreview(container) {
  const preview = container.querySelector(".publication-preview");
  if (!preview) return;
  if (!preview.src) preview.src = preview.dataset.previewSrc;
  container.classList.add("publication-visual--playing");
}

function stopPreview(container) {
  container.classList.remove("publication-visual--playing");
}

document.querySelectorAll(".publication-visual-link").forEach((container) => {
  container.addEventListener("mouseenter", () => startPreview(container));
  container.addEventListener("mouseleave", () => stopPreview(container));
  container.addEventListener("focus", () => startPreview(container));
  container.addEventListener("blur", () => stopPreview(container));
});

// Mark the section at the reader's eye line, including when arriving via a deep link.
const sectionLinks = Array.from(document.querySelectorAll(".site-nav a[href^='#']"), (link) => ({
  link,
  section: document.getElementById(link.hash.slice(1)),
})).reverse();
const header = document.querySelector(".site-header");
let activeLink;
let navigationFrame;

function updateNavigation() {
  navigationFrame = undefined;
  const eyeLine = header.offsetHeight + Math.min(window.innerHeight * 0.22, 150);
  const atBottom = window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 2;
  const item = atBottom ? sectionLinks[0] : sectionLinks.find(({ section }) => section.getBoundingClientRect().top <= eyeLine);
  const current = item?.link;
  if (current === activeLink) return;
  activeLink?.removeAttribute("aria-current");
  current?.setAttribute("aria-current", "location");
  activeLink = current;
}

function scheduleNavigationUpdate() {
  if (navigationFrame === undefined) navigationFrame = requestAnimationFrame(updateNavigation);
}

window.addEventListener("scroll", scheduleNavigationUpdate, { passive: true });
window.addEventListener("resize", scheduleNavigationUpdate);
window.addEventListener("pageshow", scheduleNavigationUpdate);
updateNavigation();
