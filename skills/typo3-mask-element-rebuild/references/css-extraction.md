# Extracting And Encapsulating The Original CSS

## 1. Find the element and the stylesheets on the old page

Work in the session scratchpad, never in the project:

```bash
cd <scratchpad>/old
curl -sk https://<old-site>/ -o index.html
grep -n '<element-wrapper-class>' index.html                 # locate the markup
grep -oE '<link[^>]+stylesheet[^>]*>' index.html              # all stylesheets
sed -n '/<style/,/<\/style>/p' index.html | head              # inline styles
```

Mask elements rendered without `id="c<uid>"`, so the `#c283` anchor in the URL
may not exist in the HTML; search for the wrapper class from the template.

Download only the site's own stylesheets; skip libraries (Bootstrap, Font
Awesome, Swiper, Owl, Featherlight, Shariff):

```bash
for u in $(grep -oE 'href="[^"]+\.css[^"]*"' index.html | sed 's/href="//;s/"$//' \
  | grep -vE 'fontawesome|all.min|bootstrap|swiper|featherlight|owl|shariff'); do
  f=$(basename "${u%%\?*}"); curl -sk "https://<old-site>$u" -o "$f"; done
```

## 2. Collect every rule that reaches the element

```bash
grep -nE 'header-image|header-video|headertwo|video-bg|lazyload' *.css
```

Search for every class used in the template, then read the surrounding blocks
(`sed -n 'from,to p'`), including the enclosing `@media` query. Also look for:

- generic classes on the element that are styled elsewhere (`.video-bg`,
  `.header-image`) and which rule wins by specificity and order;
- element selectors that hit it (`ul`, `li`, `a`, `a:hover`, `img`);
- selectors that unintentionally hit more than intended. Example: the original
  `.header-image-two li img` also matched the logo (`img.headertwologo`), so the
  logo got `width: 100%` at ≤768 px; reproduce such effects deliberately;
- `@font-face` rules for fonts used by the element (e.g. a custom display font).
  If the font is missing in the target project, use a custom property with
  `inherit` and tell the user.

A media query in `responsive.css` may be overridden by a more specific rule in
`style.css`; check which wins before copying it.

## 3. Check the target project for collisions

```bash
grep -rnE '\.(header-image|header-video|video-bg|overflow-helper)\b' \
  --include='*.css' --include='*.scss' vendor/<base-vendor> packages/<sitepackage>/Resources
grep -n -A6 '^ul li' vendor/acme/base-theme/Resources/Public/Css/base-theme.css
```

In the worked example `base-theme.css` already defined `.header-image { height: 100% }`
and `.video-bg { min-width: 100%; min-height: 100% }`, and `ul li`/`.frame ul li`
add font, colour, margin and padding. Keeping the old class names would mix
both rule sets.

## 4. Encapsulate

- Rename to unique BEM classes in the template and the CSS:
  `ce-<name>`, `ce-<name>__list`, `__item`, `__image`, `__video`, `__logo`, `__link`.
  Drop generic classes (`header-image`, `video-bg`, `lazyload` when no lazy-load
  script exists). Keep the frame classes.
- Turn invalid markup into valid markup at this point (`<ul class="ce-<name>__list">`
  around the `<li>`), and reset `margin`, `padding`, `list-style` on list and items.
- Neutralise inherited base rules explicitly where they could leak in
  (`min-width: 0; min-height: 0; transform: none; text-decoration: none`).
- Values worth tweaking become custom properties on the root class, named by
  function (global rule): `--<name>-height`, `--<name>-overlay-bg`,
  `--<name>-link-color`, `--<name>-link-font-family`, `--<name>-media-position`.
  Media queries then change the variable instead of repeating rules.
- Add accessibility details the original lacked when cheap: `alt` from the file
  reference, a link that is only shown on hover also on `:focus-visible`,
  `playsinline` on autoplay videos for iOS.
- Comment at the top: origin of the rules and every deliberate deviation.

Include the file from the frontend template:

```html
<f:asset.css identifier="<name>" href="{cb:assetPath()}/frontend.css" useNonce="1"/>
```

## 5. Modernise what only worked by accident

The original rules switched between `width: 100%; height: auto` and
`height: 100%; width: auto` at breakpoints. That covers the tile only for media
whose aspect ratio happens to fit (old site: 1900×1520 images, 1920×1080 video).
With 16:9 images or a 1280×720 video the new site showed gaps of 30–212 px above
1900 px viewport width. Replacement:

```css
.ce-name__image,
.ce-name__video {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: var(--name-media-position, center center);
}
```

This also makes scale hacks (`transform: scale(1.75)`) for mobile unnecessary.
The visible difference is the crop anchor (centre instead of left/top); expose
it as a variable and mention it.

Also check layout rules that fight each other: in the original a
`max-height: 440px` query stacked the tiles at `100vh` each while the wrapper
kept its fixed 750 px height, so the second tile was cut off. Let the wrapper
height be `auto` wherever tiles stack.
