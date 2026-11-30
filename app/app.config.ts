/**
 * Nuxt UI — global component theme.
 *
 * Nuxt UI v4 resolves each component's classes by merging, with
 * `tailwind-merge`, the theme defined here on top of its built-in defaults
 * (`slots` → `variants` → `compoundVariants`). Only the *deltas* that encode
 * this project's design language therefore need to live here — everything the
 * defaults already get right (padding scales, per-colour focus rings, …) is
 * intentionally left out to keep this file lean and avoid redundant classes.
 *
 * Every delta is drawn from the CSS token layer, so components never
 * hard-code raw values:
 *   • physical tokens (radii, shadows, motion, z-index)  → assets/css/tokens.css
 *   • semantic colours + layout (--ui-*, --ui-radius,
 *     --ui-header-height, --ui-footer-*)                 → assets/css/theme.css
 *
 * Documentation: https://ui.nuxt.com/docs/getting-started/theme/components
 */

/** Shared corner radius on the `--app-radius` curve (0.75rem base). */
const radius = "rounded-(--app-radius)";

/** Colour transition matching the motion tokens used across the site. */
const motion =
  "transition-colors duration-(--app-duration-fast) ease-(--app-ease-out-soft)";

const fieldBase = [
  "transition-all duration-300 ease-out",
  "ring-1 ring-transparent",
  "hover:ring-neutral-300/70 hover:shadow-sm",
  "focus:ring-2 focus:ring-primary-500/70 focus:shadow-md focus:shadow-primary-500/10",
  "aria-invalid:ring-error-500/70",
  "dark:ring-white/10 dark:hover:ring-white/20 dark:focus:ring-primary-400/80",
].join(" ");

export default defineAppConfig({
  ui: {
    /* ────────────────────────── Actions ────────────────────────── */

    // Buttons: heavier label + token motion. Colour/variant/focus behaviour is
    // already correct in the defaults, so it is not repeated here.
    button: {
      slots: {
        base: `font-bold rounded-3xl ${motion}`,
      },
    },

    // Badges (category chips, section eyebrows): keep label weight in sync
    // with buttons.
    badge: {
      slots: {
        base: "font-semibold",
      },
    },

    /* ────────────────────────── Surfaces ───────────────────────── */

    // Generic content card (UCard).
    card: {
      slots: {
        root: "rounded-(--app-radius-lg) shadow-(--app-shadow-card)",
        header: "p-4 sm:p-6",
        body: "p-4 sm:p-6",
        footer: "p-4 sm:p-6",
      },
    },

    // Feature card (UPageCard) — glassy surface matching the mockup:
    // leading icon beside the text (RTL-aware) on an elevated translucent
    // background, lifting on hover.
    pageCard: {
      slots: {
        root: [
          "rounded-2xl",
          "bg-accented/70 ring-1 ring-default/60 backdrop-blur-xl",
          "shadow-(--app-shadow-card)",
          "transition-all duration-(--app-duration-deliberate)",
          "hover:-translate-y-1 hover:ring-primary/40 hover:shadow-(--app-shadow-lg)",
        ],
        container: "flex items-start gap-4 p-2 sm:p-3 lg:flex",
        leading: "shrink-0",
        body: "flex-1 min-w-0",
        title: "text-base font-extrabold text-primary",
        description: "mt-1.5 text-sm leading-7 text-muted",
      },
    },

    // Blog card (UBlogPost) — skin for `ui/UIBlogCard.vue`.
    // The 16:9 media box, its placeholder states and the loading skeleton are
    // owned by that wrapper; only the visual deltas are declared here.
    blogPost: {
      slots: {
        root: [
          "h-full rounded-(--app-radius-lg) shadow-(--app-shadow-card)",
          "transition-[transform,box-shadow] duration-(--app-duration-base) ease-(--app-ease-out-soft)",
          "hover:-translate-y-1 hover:shadow-(--app-shadow-lg)",
          "motion-reduce:transition-none motion-reduce:hover:translate-y-0",
        ].join(" "),
        header: "aspect-[16/9] w-full overflow-hidden bg-muted",
        body: "min-w-0 flex-1 flex flex-col",
        meta: "mb-1 flex flex-wrap items-center gap-2",
        title: "text-lg font-bold line-clamp-2",
        description: "mt-1.5 text-sm line-clamp-2 text-pretty",
        authors: "pt-3 mt-auto flex flex-wrap items-center gap-x-2 gap-y-1",
      },
    },

    // FAQ accordion (UAccordion).
    //
    // Generic list skin: sections that need their own card geometry (the About
    // FAQ uses 48px cards) pass a `:ui` override instead of editing this block.
    // The content slot has no height animation on purpose: answers must stay in
    // the server HTML, so the panel is force-mounted and only toggles state.
    accordion: {
      slots: {
        root: "w-full",
        item: "px-4",
        header: "flex",
        trigger: [
          "flex w-full min-w-0 items-center gap-1.5 text-start",
          radius,
          "py-3.5 text-base font-semibold text-highlighted",
          "outline-primary/25 focus-visible:outline-2", // ✅ outline-3 → outline-2
          "hover:text-primary",
          motion,
        ].join(" "),
        content: "focus:outline-none",
        body: "pb-3.5 text-sm leading-7 text-muted",
        leadingIcon: "shrink-0 size-5",
        trailingIcon: [
          "shrink-0 size-5 ms-auto text-primary",
          "group-data-[state=open]:rotate-180",
          motion,
          "motion-reduce:transition-none",
        ].join(" "),
        label: "text-start break-words",
      },
    },

    /* ────────────────────────── Layout ─────────────────────────── */

    // Sticky site header — full-bleed: the page sections own the horizontal
    // padding, and the z-index comes from the shared --app-z-* scale.
    header: {
      slots: {
        container: "w-full max-w-none",
        root: "z-(--app-z-header) bg-transparent/60 backdrop-blur-md shadow-xs",
      },
    },

    // Site footer — brand chrome from the footer tokens defined in theme.css.
    footer: {
      slots: {
        root: "bg-(--ui-footer-bg) text-(--ui-footer-text)",
        container: "mx-auto max-w-7xl px-4 py-6 sm:px-6 lg:px-8 lg:py-8",
      },
    },

    /* ────────────────────────── Forms ──────────────────────────── */

    // Vertical rhythm between fields in a form.
    form: {
      base: "space-y-5",
    },

    // Field label / description / hint / error copy on the semantic tokens.
    formField: {
      slots: {
        label: "font-medium text-highlighted",
        description: "text-xs text-muted",
        hint: "text-xs text-muted",
        error: "mt-1.5 text-xs text-error",
      },
    },

    input: {
      slots: {
        base: `rounded-sm min-h-10 py-3 ${fieldBase}`,
      },
    },
    select: {
      slots: {
        base: `rounded-sm min-h-10 py-3 ${fieldBase}`,
      },
    },
    textarea: {
      slots: {
        base: `rounded-sm py-3 ${fieldBase}`,
      },
    },
    navigationMenu: {
      slots: {
        // استایل پایه برای همه آیتم‌های لینک
        link: "flex items-center gap-1 ",
        linkLabel: "block text-base font-bold text-center",
      },
    },
  },
});
