/* Selecting a person shows their papers and blog posts together. In the Blog
   tab it narrows the list to their posts. Selecting an item previews it and
   highlights its authors. Hover and keyboard focus give a temporary filter. */
(function () {
  const root = document.querySelector("[data-home]");
  if (!root) return;
  const items = [...root.querySelectorAll("[data-paper], [data-post]")];
  const itemId = (item) => item.dataset.paper || item.dataset.post;
  const allLink = root.querySelector(".research .all");
  const empty = root.querySelector(".empty-work");
  const people = [...root.querySelectorAll("[data-person]")];
  const tabs = [...root.querySelectorAll("[data-show]")];
  const authorsOf = (item) => (item.dataset.authors || "").split(" ").filter(Boolean);
  const list = root.querySelector(".papers");
  const listBox = list.closest(".scroll");
  const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;

  let kind = "published";
  let person = null;        // the clicked person's id
  let expanded = null;      // the opened item
  let pointedPerson = null; // while the pointer or keyboard focus is on a person
  let pointedItem = null;   // while the pointer or keyboard focus is on a paper or post
  let timer = 0;
  let intent = 0;    // a short wait before a person's work replaces the list
  let shownKey = ""; // which items are listed, so the entrance only plays when that changes

  function render() {
    const who = person || pointedPerson;  // a click wins over pointing
    const which = expanded || pointedItem;

    const blogOnly = kind === "blog";
    const filterKind = !who || blogOnly;
    items.forEach((item) => {
      item.hidden = (filterKind && item.dataset.kind !== kind) || (who && !authorsOf(item).includes(who));
    });
    const shown = items.filter((p) => !p.hidden);
    empty.hidden = shown.length > 0;
    if (!empty.hidden) empty.textContent = blogOnly ? "No blog posts by this person yet." : "No work listed for this person yet.";
    const key = shown.map(itemId).join(" ");
    if (key !== shownKey) {
      shownKey = key;
      listBox.scrollTop = 0;
      if (!calm) {
        // Play the entrance again: each item drops in a moment after the one above it.
        shown.forEach((p, i) => {
          p.classList.remove("enter");
          p.style.animationDelay = Math.min(i, 12) * 32 + "ms";
        });
        void list.offsetWidth;
        shown.forEach((p) => p.classList.add("enter"));
      }
    }
    // Preserve an open preview during a temporary hover, and close it on a filter change.
    if (expanded && expanded.hidden && !(pointedPerson && !person)) { open(null); return render(); }

    const keep = which ? new Set(authorsOf(which)) : null;
    people.forEach((el) => {
      el.classList.toggle("dim", !!keep && !keep.has(el.dataset.person));
      el.classList.toggle("on", el.dataset.person === who);
    });

    tabs.forEach((t) => t.setAttribute("aria-pressed", filterKind && t.dataset.show === kind));
    const href = blogOnly ? "blog.html" : "publications.html";
    if (allLink.getAttribute("href") !== href) {
      allLink.href = href;
      allLink.textContent = blogOnly ? "All posts" : "All papers";
    }
    root.querySelectorAll(".scroll").forEach(updateFade);
  }

  /* Pointing. Each column only listens while nothing in it is clicked. */
  function pointAt(target) {
    clearTimeout(timer);
    clearTimeout(intent);
    if (target.person) {
      if (person) return;
      // Passing over a person on the way somewhere else should not reshuffle the list.
      intent = setTimeout(() => { pointedPerson = target.person; render(); }, 90);
    } else {
      if (expanded) return;
      pointedItem = target.item;
      render();
    }
  }
  function pointAway() {
    clearTimeout(timer);
    clearTimeout(intent);
    timer = setTimeout(() => { pointedPerson = null; pointedItem = null; render(); }, 160); // no flicker between neighbours
  }
  function watch(el, target) {
    el.addEventListener("mouseenter", () => pointAt(target));
    el.addEventListener("mouseleave", pointAway);
    el.addEventListener("focusin", () => pointAt(target));
    el.addEventListener("focusout", pointAway);
  }

  /* Opening an item shows its preview and links. */
  function setOpen(el, isOpen) {
    const row = el.querySelector(".row"), detail = el.querySelector(".detail"), video = el.querySelector("video");
    el.classList.toggle("open", isOpen);
    row.setAttribute("aria-expanded", isOpen);
    detail.inert = !isOpen;
    if (video) { if (isOpen) video.play().catch(() => {}); else video.pause(); }
  }
  function open(el) {
    if (expanded) setOpen(expanded, false);
    expanded = el;
    if (expanded) setOpen(expanded, true);
    pointedItem = null;
    remember();
  }
  function choose(id) {
    person = id;
    pointedPerson = null;
    remember();
  }

  /* The address names what is chosen, so a view can be shared: #item, #person-id, or both. */
  function remember() {
    const selection = expanded ? itemId(expanded) : kind === "blog" && "blog";
    const parts = [selection, person && "person-" + person].filter(Boolean);
    history.replaceState(null, "", parts.length ? "#" + parts.join("&") : location.pathname + location.search);
  }

  people.forEach((el) => {
    const id = el.dataset.person;
    watch(el, { person: id });
    el.addEventListener("click", (event) => {
      event.preventDefault();
      clearTimeout(intent);
      const lettingGo = person === id; // clicking the chosen person again lets go
      if (lettingGo && expanded) kind = expanded.dataset.kind; // keep the open item in the list that comes back
      choose(lettingGo ? null : id);
      render();
    });
  });
  items.forEach((el) => {
    watch(el, { item: el });
    el.querySelector(".row").addEventListener("click", (event) => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      open(expanded === el ? null : el); // clicking the open item again closes it
      render();
    });
  });
  tabs.forEach((t) => t.addEventListener("click", () => {
    clearTimeout(intent);
    pointedItem = null;
    kind = t.dataset.show;
    choose(null); // a tab always shows its whole list
    render();
  }));
  document.addEventListener("keydown", (event) => {
    if (event.key !== "Escape") return;
    if (expanded) open(null); else if (person) choose(null); // close the item first, then let go of the person
    render();
  });

  /* A soft fade at the bottom of a column while there is more to scroll. */
  function updateFade(box) {
    box.classList.toggle("more-below", box.scrollTop + box.clientHeight < box.scrollHeight - 4);
  }
  root.querySelectorAll(".scroll").forEach((box) => {
    box.addEventListener("scroll", () => updateFade(box), { passive: true });
  });
  addEventListener("resize", () => root.querySelectorAll(".scroll").forEach(updateFade));

  /* Restore a shared view. */
  for (const part of decodeURIComponent(location.hash.slice(1)).split("&")) {
    if (part === "blog" && tabs.some((t) => t.dataset.show === "blog")) kind = "blog";
    const linkedItem = items.find((p) => itemId(p) === part);
    const linkedPerson = part.startsWith("person-") && people.find((p) => p.dataset.person === part.slice(7));
    if (linkedPerson) person = linkedPerson.dataset.person;
    if (linkedItem) { kind = linkedItem.dataset.kind; expanded = linkedItem; setOpen(expanded, true); }
  }
  render();
  if (expanded) expanded.scrollIntoView({ block: "nearest" });
  else if (kind === "blog" || person) list.closest(".research").scrollIntoView({ block: "start" });
})();
