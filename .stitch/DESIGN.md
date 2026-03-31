# The Design System: Editorial Mobility

## 1. Overview & Creative North Star
### Creative North Star: "The Guided Kinetic"
The design system moves beyond the utility of a standard gig-economy tool to become a high-end editorial experience for the Indonesian road. We reject the "budget app" aesthetic of flat grids and harsh borders. Instead, we embrace **The Guided Kinetic**—a philosophy that mirrors the fluid movement of Jakarta traffic: constant, energetic, yet intentionally channeled.

Through **intentional asymmetry** (placing high-action elements off-center to guide the thumb) and **tonal depth** (using layers instead of lines), we create a premium workspace for partners. This is not just a dashboard; it is a high-performance cockpit that feels trusted, local, and sophisticated.

---

## 2. Colors
Our palette is rooted in the "Grab Green" heritage but evolved for 24/7 legibility in the Indonesian sun and humid nights.

* **The Primary Engine:** `primary` (#52e078) and `primary_container` (#00b14f). We use these for high-energy momentum.
* **The Midnight Canvas:** `surface` (#121416) serves as our foundation, ensuring map glare is minimized during night shifts.
* **The "No-Line" Rule:** 1px solid borders are strictly prohibited for sectioning. Boundaries must be defined solely through background shifts. For example, a card using `surface_container_highest` should sit directly on a `surface` background.
* **Surface Hierarchy & Nesting:** Use `surface_container_lowest` (#0c0e10) for the most recessed elements and `surface_bright` (#37393b) for elements that need to pop. Treat the UI as stacked sheets of fine, dark paper.
* **The Glass & Gradient Rule:** Floating action buttons (FABs) and navigation overlays must use semi-transparent surface colors with a `backdrop-blur`.
* **Signature Textures:** For the "Earning" or "Go Online" hero sections, use a subtle gradient transitioning from `primary` (#52e078) to `primary_container` (#00b14f) at a 135-degree angle to provide a "liquid" premium polish.

---

## 3. Typography
We utilize a dual-font strategy to balance editorial authority with high-speed legibility.

* **Display & Headline (Plus Jakarta Sans):** Chosen for its local resonance and modern geometric rhythm. Use `display-lg` for daily earning totals to make the partner's success feel monumental.
* **Title & Body (Inter):** The workhorse. `inter` provides maximum clarity for street names and customer notes.
* **The Editorial Scale:**
  * **Headline-LG (2rem):** Used for "Status" changes (e.g., *Terima Pesanan*).
  * **Body-MD (0.875rem):** The standard for secondary information, ensuring high information density without clutter.
  * **Label-SM (0.6875rem):** Reserved strictly for micro-data (e.g., distance in km or timestamp).

---

## 4. Elevation & Depth
In this system, depth is a functional tool for "glanceability," not just an aesthetic choice.

* **The Layering Principle:** Stacking determines importance. A driver's active trip card should use `surface_container_high` to visually "float" above the map.
* **Ambient Shadows:** When a card must float (like a new order alert), use a 24px blur with 6% opacity. The shadow color should be a tinted version of `on_surface` to mimic natural tropical light.
* **The "Ghost Border" Fallback:** If accessibility requires a stroke (e.g., in high-glare outdoor settings), use the `outline_variant` token at 15% opacity. Never use 100% opaque lines.
* **Glassmorphism:** Navigation bars and status overlays must utilize `surface` colors at 80% opacity with a `blur(20px)` effect, allowing the vibrant map heat overlays (`tertiary` / #ffba3f) to bleed through the UI softly.

---

## 5. Components

### High-Velocity Buttons
* **Primary (Accept/Start):** Uses `primary_container`. Height: 64px (Large target). Roundedness: `xl` (1.5rem).
* **Secondary (Details):** Uses `secondary_container` with `on_secondary_container` text.
* **Tertiary (Cancel/Offline):** Ghost style with `error` text for high-stakes visibility.

### Cards & Lists
* **The Separation Rule:** Forbid divider lines. Separate list items using `spacing-4` (1rem) of vertical white space or by alternating between `surface_container_low` and `surface_container`.
* **Interaction:** Every card must have a corner radius of `lg` (1rem) to feel organic and approachable.

### The "Heat Map" Overlay
* **High Demand:** `error` (#ffb4ab).
* **Moderate Demand:** `tertiary` (#ffba3f).
* **Stable:** `primary` (#52e078) at 30% opacity.
* These must be rendered with a "Soft Glow" effect—no hard edges between demand zones.

### Progress & Status
* **Earnings Progress:** Use a thick (8px) bar with `primary` and a `surface_variant` track.
* **Status Indicators:** Large, circular `primary_fixed` glows for "Online" and `secondary` for "Offline."

---

## 6. Do's and Don'ts

### Do
* **Do** use `spacing-6` (1.5rem) as your standard horizontal gutter to provide "Breathing Room" for tired eyes.
* **Do** use `plusJakartaSans` for any currency-related numbers to emphasize the "Premium Earners" brand.
* **Do** prioritize "Thumb-Zone" ergonomics; place the most critical "Accept" buttons in the bottom-third of the screen.

### Don't
* **Don't** use pure black (#000000) for backgrounds. Use `surface` (#121416) to avoid OLED "smearing" during scrolling.
* **Don't** use more than two levels of nesting. If a container is inside a container, the third level must be defined by a `primary` tint, not another grey shade.
* **Don't** use standard system icons. Icons should be customized with a 2px stroke weight to match the `outline` token's visual weight.
