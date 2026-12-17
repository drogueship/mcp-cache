# UI, Layers, Graphics & Animation

_Sections: 52_

---

# Fonts

Source: https://developer.repebble.com/guides/app-resources/fonts/

## Using Fonts

Text drawn in a Pebble app can be drawn using a variety of built-in fonts or a custom font specified as a project resource.

Custom font resources must be in the `.ttf` (TrueType font) format. When the app is built, the font file is processed by the SDK according to the `compatibility` (See [_Font Compatibility_](#font-compatibility)) and `characterRegex` fields (see [_Choosing Font Characters_](#choosing-font-characters)), the latter of which is a standard Python regex describing the character set of the resulting font.

## System Fonts

All of the built-in system fonts are available to use with [`fonts_get_system_font()`](https://developer.repebble.com/docs/c/Graphics/Fonts.md#fonts_get_system_font "fonts\_get\_system\_font"). See [_System Fonts_](https://developer.repebble.com/guides/app-resources/system-fonts.md) for a complete list with sample images. Examples of using a built-in system font in code are [shown below](#using-a-system-font).

### Limitations

There are limitations to the Bitham, Roboto, Droid and LECO fonts, owing to the memory space available on Pebble, which only contain a subset of the default character set.

- Roboto 49 Bold Subset - contains digits and a colon.
- Bitham 34/42 Medium Numbers - contain digits and a colon.
- Bitham 18/34 Light Subset - only contains a few characters and is not suitable for displaying general text.
- LECO Number sets - suitable for number-only usage.

## Using a System Font

Using a system font is the easiest choice when displaying simple text. For more advanced cases, a custom font may be advantageous. A system font can be obtained at any time, and the developer is not responsible for destroying it when they are done with it. Fonts can be used in two modes:

```
// Use a system font in a TextLayertext\_layer\_set\_font(s\_text\_layer, fonts\_get\_system\_font(FONT\_KEY\_GOTHIC\_24));
```

```
// Use a system font when drawing text manuallygraphics\_draw\_text(ctx, text, fonts\_get\_system\_font(FONT\_KEY\_GOTHIC\_24), bounds,GTextOverflowModeWordWrap, GTextAlignmentCenter, NULL);
```

## Adding a Custom Font

After placing the font file in the project's `resources` directory, the custom font can be added to a project as `font` `type` item in the `media` array in `package.json`. The `name` field's contents will be made available at compile time with `RESOURCE_ID_` at the front, and should end with the desired font size, after an underscore. For example:

```
"resources": {"media": [{"type": "font","name": "EXAMPLE\_FONT\_20","file": "example\_font.ttf"}]}
```

SDK 4.39 and later take the size from the last number in the name that stands on its own between underscores, so `FONT_PIXEL8BIT_24` is 24 pixels high. SDK 4.38 and earlier take the first number anywhere in the name instead, so keep other numbers out of the name when building with them. To set the size directly, add `pixelHeight`. SDK 4.9.179 and later read it; earlier SDKs ignore it, and there the example below builds at 2 pixels:

```
{"type": "font","name": "RETRO\_2\_FONT\_20","file": "retro\_2.ttf","pixelHeight": 20}
```

A font with `extended` set still takes its baseline from the number in its name, so keep the size in the name there too.

**Important**  

The maximum recommended font size is 48.

## Using a Custom Font

Unlike a system font, a custom font must be loaded and unloaded by the developer. Once this has been done, the font can easily be used in a similar manner.

When the app initializes, load the font from resources using the generated `RESOURCE_ID`:

```
// Declare a file-scope variablestatic GFont s\_font;
```

```
// Load the custom fonts\_font = fonts\_load\_custom\_font(resource\_get\_handle(RESOURCE\_ID\_EXAMPLE\_FONT\_20));
```

The font can now be used in two modes - with a [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer"), or when drawing text manually in a [`LayerUpdateProc`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#LayerUpdateProc "LayerUpdateProc"):

```
// Use a custom font in a TextLayertext\_layer\_set\_font(s\_text\_layer, s\_font);
```

```
// Use a custom font when drawing text manuallygraphics\_draw\_text(ctx, text, s\_font, bounds, GTextOverflowModeWordWrap,GTextAlignmentCenter, NULL);
```

## Font Compatibility

The font rendering process was improved in SDK 2.8. However, in some cases this may cause the appearance of custom fonts to change slightly. To revert to the old rendering process, add `"compatibility": "2.7"` to your font's object in the `media` array (shown above) in `package.json`.

## Choosing Font Characters

By default, the maximum number of supported characters is generated for a font resource. In most cases this will be far too many, and can bloat the size of the app. To optimize the size of your font resources you can use a standard regular expression (or 'regex') string to limit the number of characters to only those you require.

The table below outlines some example regular expressions to use for limiting font character sets in common watchapp scenarios:

| Expression | Result |
| --- | --- |
| `[-~]` | ASCII characters only. |
| `[0-9]` | Numbers only. |
| `[0-9]` | Numbers and spaces only. |
| `[a-zA-Z]` | Letters only. |
| `[a-zA-Z]` | Letters and spaces only. |
| `[0-9:APM]` | Time strings only (e.g.: "12:45 AM"). |
| `[0-9:A-Za-z]` | Time and date strings (e.g.: "12:43 AM Wednesday 3rd March 2015". |
| `[0-9:A-Za-z°]` | Time, date, and degree symbol for temperature gauges. |
| `[0-9°CF]` | Numbers and degree symbol with 'C' and 'F' for temperature gauges. |

Add the `characterRegex` key to any font objects in `package.json`'s `media` array.

```
"media": [{"characterRegex": "[:0-9]","type": "font","name": "EXAMPLE\_FONT\_20","file": "example\_font.ttf"}]
```

Check out [regular-expressions.info](http://www.regular-expressions.info/tutorial.html) to learn more about how to use regular expressions.


---


---

# System Fonts

Source: https://developer.repebble.com/guides/app-resources/system-fonts/

The tables below show all the system font identifiers available in the Pebble SDK, sorted by family. A sample of each is also shown.

## Available System Fonts

### Raster Gothic

 Available Font Keys | Basalt Preview | Emery Preview || `FONT_KEY_GOTHIC_14` | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/gothic_14_preview.png) | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/gothic_14_emery.png) |
| `FONT_KEY_GOTHIC_14_BOLD` | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/gothic_14_bold_preview.png) | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/gothic_14_bold_emery.png) |
| `FONT_KEY_GOTHIC_18` | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/gothic_18_preview.png) | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/gothic_18_emery.png) |
| `FONT_KEY_GOTHIC_18_BOLD` | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/gothic_18_bold_preview.png) | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/gothic_18_bold_emery.png) |
| `FONT_KEY_GOTHIC_24` | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/gothic_24_preview.png) | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/gothic_24_emery.png) |
| `FONT_KEY_GOTHIC_24_BOLD` | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/gothic_24_bold_preview.png) | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/gothic_24_bold_emery.png) |
| `FONT_KEY_GOTHIC_28` | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/gothic_28_preview.png) | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/gothic_28_emery.png) |
| `FONT_KEY_GOTHIC_28_BOLD` | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/gothic_28_bold_preview.png) | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/gothic_28_bold_emery.png) |

### Bitham

 Available Font Keys | Basalt Preview | Emery Preview || `FONT_KEY_BITHAM_30_BLACK` | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/bitham_30_black_preview.png) | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/bitham_30_black_emery.png) |
| `FONT_KEY_BITHAM_34_MEDIUM_NUMBERS` | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/bitham_34_medium_numbers_preview.png) | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/bitham_34_medium_numbers_emery.png) |
| `FONT_KEY_BITHAM_42_BOLD` | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/bitham_42_bold_preview.png) | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/bitham_42_bold_emery.png) |
| `FONT_KEY_BITHAM_42_LIGHT` | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/bitham_42_light_preview.png) | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/bitham_42_light_emery.png) |
| `FONT_KEY_BITHAM_42_MEDIUM_NUMBERS` | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/bitham_42_medium_numbers_preview.png) | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/bitham_42_medium_numbers_emery.png) |

### Roboto/Droid Serif

 Available Font Keys | Basalt Preview | Emery Preview || `FONT_KEY_ROBOTO_CONDENSED_21` | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/roboto_21_condensed_preview.png) | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/roboto_21_condensed_emery.png) |
| `FONT_KEY_ROBOTO_BOLD_SUBSET_49` | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/roboto_49_bold_subset_preview.png) | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/roboto_49_bold_subset_emery.png) |
| `FONT_KEY_DROID_SERIF_28_BOLD` | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/droid_28_bold_preview.png) | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/droid_28_bold_emery.png) |

### LECO

 Available Font Keys | Basalt Preview | Emery Preview || `FONT_KEY_LECO_20_BOLD_NUMBERS` | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/leco_20_bold_preview.png) | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/leco_20_bold_emery.png) |
| `FONT_KEY_LECO_26_BOLD_NUMBERS_AM_PM` | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/leco_26_bold_preview.png) | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/leco_26_bold_emery.png) |
| `FONT_KEY_LECO_28_LIGHT_NUMBERS` | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/leco_28_light_preview.png) | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/leco_28_light_emery.png) |
| `FONT_KEY_LECO_32_BOLD_NUMBERS` | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/leco_32_bold_preview.png) | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/leco_32_bold_emery.png) |
| `FONT_KEY_LECO_36_BOLD_NUMBERS` | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/leco_36_bold_preview.png) | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/leco_36_bold_emery.png) |
| `FONT_KEY_LECO_38_BOLD_NUMBERS` | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/leco_38_bold_preview.png) | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/leco_38_bold_emery.png) |
| `FONT_KEY_LECO_42_NUMBERS` | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/leco_42_preview.png) | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/leco_42_emery.png) |
| `FONT_KEY_LECO_60_NUMBERS_AM_PM` | _Emery and newer only_ | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/leco_60_emery.png) |
| `FONT_KEY_LECO_60_BOLD_NUMBERS_AM_PM` | _Emery and newer only_ | ![](https://developer.repebble.com/assets/images/guides/app-resources/fonts/leco_60_bold_emery.png) |

## Obtaining System Font Files

The following system fonts are available to developers in the SDK can be found online for use in design mockups:

- [Raster Gothic](https://www.marksimonson.com/fonts/view/raster-gothic/) - By Mark Simonson

- [Gotham (Bitham)](http://www.typography.com/fonts/gotham/overview/) - Available from Typography.com

- [Droid Serif](https://www.1001fonts.com/droid-serif-font.html) - Available from 1001 Fonts

- [Roboto](https://fonts.google.com/specimen/Roboto) - Available from Google Fonts

- [LECO 1976](https://www.myfonts.com/fonts/carnoky/leco-1976/) - Available from Myfonts.com

## Using Emoji Fonts

A subset of the built-in system fonts support the use of a set of emoji characters. These are the Gothic 24, Gothic 24 Bold, Gothic 18, and Gothic 18 Bold fonts, but do not include the full range.

To print an emoji on Pebble, specify the code in a character string like the one shown below when using a [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer"), or [`graphics_draw_text()`](https://developer.repebble.com/docs/c/Graphics/Drawing_Text.md#graphics_draw_text "graphics\_draw\_text"):

```
text\_layer\_set\_text(s\_layer, "Smiley face: \U0001F603");
```

An app containing a [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer") displaying the above string will look similar to this:

![emoji-screenshot](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-screenshot.png)

The supported characters are listed below with their corresponding Unicode codepoints, alongside how each one is rendered on Pebble. _Jumbomoji_ shows the 80×80 SVG that PebbleOS uses when a notification body is just that one emoji.

| Codepoint | Symbol | Pebble (small) | Pebble (large) | Jumbomoji | Name |
| --- | --- | --- | --- | --- | --- |
| `U+231A` | ⌚ | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+231A.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+231A.png) | | Watch _(new)_ |
| `U+263A` | ☺ | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+263A.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+263A.png) | | White Smiling Face |
| `U+2620` | ☠ | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+2620.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+2620.png) | | Skull and Crossbones _(new)_ |
| `U+26A7` | ⚧ | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+26A7.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+26A7.png) | | Transgender Symbol _(new)_ |
| `U+2705` | ✅ | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+2705.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+2705.png) | | Check Mark Button _(new)_ |
| `U+270B` | ✋ | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+270B.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+270B.png) | | Raised Hand |
| `U+270C` | ✌ | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+270C.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+270C.png) | | Victory Hand |
| `U+2728` | ✨ | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+2728.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+2728.png) | | Sparkles _(new)_ |
| `U+274E` | ❎ | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+274E.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+274E.png) | | Cross Mark Button _(new)_ |
| `U+2757` | ❗ | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+2757.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+2757.png) | | Red Exclamation Mark _(new)_ |
| `U+2763` | ❣ | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+2763.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+2763.png) | | Heavy Heart Exclamation _(new)_ |
| `U+2764` | ❤ | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+2764.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+2764.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/jumbo/Pebble_80x80_Emoji_heart.svg) | Heavy Black Heart |
| `U+2B50` | ⭐ | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+2B50.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+2B50.png) | | Star _(new)_ |
| `U+1F319` | 🌙 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F319.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F319.png) | | Crescent Moon _(new)_ |
| `U+1F31F` | 🌟 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F31F.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F31F.png) | | Glowing Star _(new)_ |
| `U+1F337` | 🌷 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F337.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F337.png) | | Tulip _(new)_ |
| `U+1F338` | 🌸 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F338.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F338.png) | | Cherry Blossom _(new)_ |
| `U+1F33A` | 🌺 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F33A.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F33A.png) | | Hibiscus _(new)_ |
| `U+1F340` | 🍀 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F340.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F340.png) | | Four Leaf Clover _(new)_ |
| `U+1F37A` | 🍺 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F37A.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F37A.png) | | Beer Mug |
| `U+1F37B` | 🍻 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F37B.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F37B.png) | | Clinking Beer Mugs |
| `U+1F389` | 🎉 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F389.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F389.png) | | Party Popper |
| `U+1F3B6` | 🎶 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F3B6.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F3B6.png) | | Musical Notes _(new)_ |
| `U+1F3F3` | 🏳 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F3F3.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F3F3.png) | | Waving White Flag _(new)_ |
| `U+1F425` | 🐥 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F425.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F425.png) | | Front-Facing Baby Chick |
| `U+1F440` | 👀 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F440.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F440.png) | | Eyes _(new)_ |
| `U+1F44D` | 👍 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F44D.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F44D.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/jumbo/Pebble_80x80_Emoji_thumbs_up.svg) | Thumbs Up |
| `U+1F44E` | 👎 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F44E.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F44E.png) | | Thumbs Down |
| `U+1F480` | 💀 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F480.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F480.png) | | Skull _(new)_ |
| `U+1F493` | 💓 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F493.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F493.png) | | Beating Heart |
| `U+1F494` | 💔 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F494.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F494.png) | | Broken Heart |
| `U+1F495` | 💕 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F495.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F495.png) | | Two Hearts |
| `U+1F496` | 💖 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F496.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F496.png) | | Sparkling Heart |
| `U+1F497` | 💗 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F497.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F497.png) | | Growing Heart |
| `U+1F498` | 💘 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F498.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F498.png) | | Heart with Arrow |
| `U+1F499` | 💙 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F499.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F499.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/jumbo/Pebble_80x80_Emoji_heart.svg) | Blue Heart |
| `U+1F49A` | 💚 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F49A.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F49A.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/jumbo/Pebble_80x80_Emoji_heart.svg) | Green Heart |
| `U+1F49B` | 💛 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F49B.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F49B.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/jumbo/Pebble_80x80_Emoji_heart.svg) | Yellow Heart |
| `U+1F49C` | 💜 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F49C.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F49C.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/jumbo/Pebble_80x80_Emoji_heart.svg) | Purple Heart |
| `U+1F49D` | 💝 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F49D.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F49D.png) | | Heart with Ribbon |
| `U+1F49E` | 💞 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F49E.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F49E.png) | | Revolving Hearts |
| `U+1F49F` | 💟 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F49F.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F49F.png) | | Heart Decoration |
| `U+1F4A1` | 💡 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F4A1.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F4A1.png) | | Light Bulb _(new)_ |
| `U+1F4A3` | 💣 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F4A3.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F4A3.png) | | Bomb _(new)_ |
| `U+1F4A5` | 💥 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F4A5.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F4A5.png) | | Collision _(new)_ |
| `U+1F4A9` | 💩 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F4A9.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F4A9.png) | | Pile of Poo |
| `U+1F4AF` | 💯 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F4AF.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F4AF.png) | | Hundred Points _(new)_ |
| `U+1F5A4` | 🖤 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F5A4.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F5A4.png) | | Black Heart _(new)_ |
| `U+1F600` | 😀 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F600.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F600.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/jumbo/Pebble_80x80_Emoji_big_open_smile.svg) | Grinning Face |
| `U+1F601` | 😁 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F601.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F601.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/jumbo/Pebble_80x80_Emoji_smiling_with_teeth.svg) | Beaming Face with Smiling Eyes |
| `U+1F602` | 😂 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F602.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F602.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/jumbo/Pebble_80x80_Emoji_laughing_with_tears.svg) | Face with Tears of Joy |
| `U+1F603` | 😃 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F603.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F603.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/jumbo/Pebble_80x80_Emoji_big_open_smile.svg) | Smiling Face with Open Mouth |
| `U+1F604` | 😄 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F604.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F604.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/jumbo/Pebble_80x80_Emoji_big_smile.svg) | Smiling Face with Smiling Eyes |
| `U+1F605` | 😅 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F605.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F605.png) | | Smiling Face with Cold Sweat |
| `U+1F606` | 😆 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F606.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F606.png) | | Smiling Face with Closed Eyes |
| `U+1F607` | 😇 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F607.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F607.png) | | Smiling Face with Halo |
| `U+1F608` | 😈 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F608.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F608.png) | | Smiling Face with Horns |
| `U+1F609` | 😉 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F609.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F609.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/jumbo/Pebble_80x80_Emoji_wink.svg) | Winking Face |
| `U+1F60A` | 😊 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F60A.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F60A.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/jumbo/Pebble_80x80_Emoji_smiling_blush.svg) | Smiling Face with Smiling Eyes |
| `U+1F60B` | 😋 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F60B.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F60B.png) | | Face Savoring Food |
| `U+1F60C` | 😌 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F60C.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F60C.png) | | Relieved Face |
| `U+1F60D` | 😍 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F60D.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F60D.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/jumbo/Pebble_80x80_Emoji_smiling_hearts.svg) | Smiling Face with Heart-Eyes |
| `U+1F60E` | 😎 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F60E.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F60E.png) | | Smiling Face with Sunglasses |
| `U+1F60F` | 😏 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F60F.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F60F.png) | | Smirking Face |
| `U+1F610` | 😐 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F610.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F610.png) | | Neutral Face |
| `U+1F611` | 😑 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F611.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F611.png) | | Expressionless Face |
| `U+1F612` | 😒 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F612.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F612.png) | | Unamused Face |
| `U+1F613` | 😓 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F613.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F613.png) | | Face with Cold Sweat |
| `U+1F614` | 😔 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F614.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F614.png) | | Pensive Face |
| `U+1F615` | 😕 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F615.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F615.png) | | Confused Face |
| `U+1F616` | 😖 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F616.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F616.png) | | Confounded Face |
| `U+1F617` | 😗 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F617.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F617.png) | | Kissing Face |
| `U+1F618` | 😘 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F618.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F618.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/jumbo/Pebble_80x80_Emoji_kissing_with_heart.svg) | Face Blowing a Kiss |
| `U+1F619` | 😙 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F619.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F619.png) | | Kissing Face with Smiling Eyes |
| `U+1F61A` | 😚 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F61A.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F61A.png) | | Kissing Face with Closed Eyes |
| `U+1F61B` | 😛 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F61B.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F61B.png) | | Face with Tongue |
| `U+1F61C` | 😜 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F61C.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F61C.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/jumbo/Pebble_80x80_Emoji_wink_tongue.svg) | Winking Face with Tongue |
| `U+1F61D` | 😝 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F61D.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F61D.png) | | Squinting Face with Tongue |
| `U+1F61E` | 😞 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F61E.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F61E.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/jumbo/Pebble_80x80_Emoji_sad.svg) | Disappointed Face |
| `U+1F61F` | 😟 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F61F.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F61F.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/jumbo/Pebble_80x80_Emoji_sad.svg) | Worried Face |
| `U+1F620` | 😠 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F620.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F620.png) | | Angry Face |
| `U+1F621` | 😡 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F621.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F621.png) | | Pouting Face |
| `U+1F622` | 😢 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F622.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F622.png) | | Crying Face |
| `U+1F623` | 😣 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F623.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F623.png) | | Persevering Face |
| `U+1F624` | 😤 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F624.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F624.png) | | Face with Steam from Nose |
| `U+1F625` | 😥 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F625.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F625.png) | | Sad but Relieved Face |
| `U+1F626` | 😦 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F626.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F626.png) | | Frowning Face with Open Mouth |
| `U+1F627` | 😧 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F627.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F627.png) | | Anguished Face |
| `U+1F628` | 😨 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F628.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F628.png) | | Fearful Face |
| `U+1F629` | 😩 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F629.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F629.png) | | Weary Face |
| `U+1F62A` | 😪 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F62A.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F62A.png) | | Sleepy Face |
| `U+1F62B` | 😫 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F62B.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F62B.png) | | Tired Face |
| `U+1F62C` | 😬 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F62C.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F62C.png) | | Grimacing Face |
| `U+1F62D` | 😭 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F62D.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F62D.png) | | Loudly Crying Face |
| `U+1F62E` | 😮 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F62E.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F62E.png) | | Face with Open Mouth |
| `U+1F62F` | 😯 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F62F.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F62F.png) | | Hushed Face |
| `U+1F630` | 😰 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F630.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F630.png) | | Anxious Face with Sweat |
| `U+1F631` | 😱 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F631.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F631.png) | | Face Screaming in Fear |
| `U+1F632` | 😲 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F632.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F632.png) | | Astonished Face |
| `U+1F633` | 😳 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F633.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F633.png) | | Flushed Face |
| `U+1F634` | 😴 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F634.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F634.png) | | Sleeping Face |
| `U+1F635` | 😵 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F635.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F635.png) | | Dizzy Face |
| `U+1F636` | 😶 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F636.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F636.png) | | Face Without Mouth |
| `U+1F637` | 😷 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F637.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F637.png) | | Face with Medical Mask |
| `U+1F643` | 🙃 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F643.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F643.png) | | Upside-Down Face _(new)_ |
| `U+1F644` | 🙄 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F644.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F644.png) | | Face with Rolling Eyes _(new)_ |
| `U+1F64F` | 🙏 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F64F.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F64F.png) | | Folded Hands |
| `U+1F917` | 🤗 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F917.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F917.png) | | Hugging Face _(new)_ |
| `U+1F918` | 🤘 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F918.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F918.png) | | Sign of the Horns _(new)_ |
| `U+1F91D` | 🤝 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F91D.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F91D.png) | | Handshake _(new)_ |
| `U+1F923` | 🤣 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F923.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F923.png) | | Rolling on the Floor Laughing _(new)_ |
| `U+1F924` | 🤤 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F924.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F924.png) | | Drooling Face _(new)_ |
| `U+1F929` | 🤩 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F929.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F929.png) | | Star-Struck _(new)_ |
| `U+1F92A` | 🤪 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F92A.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F92A.png) | | Zany Face _(new)_ |
| `U+1F92C` | 🤬 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F92C.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F92C.png) | | Face with Symbols on Mouth _(new)_ |
| `U+1F92E` | 🤮 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F92E.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F92E.png) | | Face Vomiting _(new)_ |
| `U+1F970` | 🥰 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F970.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F970.png) | | Smiling Face with Hearts _(new)_ |
| `U+1F97A` | 🥺 | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/small/U+1F97A.png) | ![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-glyphs/large/U+1F97A.png) | | Pleading Face _(new)_ |

### Deprecated Emoji Symbols

The following emoji characters are no longer available on the Aplite platform.

![](https://developer.repebble.com/assets/images/guides/pebble-apps/resources/emoji-unsupported.png)


---


---

# Animations

Source: https://developer.repebble.com/guides/graphics-and-animations/animations/

The [`Animation`](https://developer.repebble.com/docs/c/User_Interface/Animation.md "Animation") API allows a variety of different types of value to be smoothly animated from an initial value to a new value over time. Animations can also use built-in easing curves to affect how the transition behaves.

## Using PropertyAnimations

The most common use of animations is to move a [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer") (or similar) around the display. For example, to show or hide some information or animate the time changing in a watchface.

The simplest method of animating a [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer") (such as a [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer")) is to use a [`PropertyAnimation`](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md "PropertyAnimation"), which animates a property of the target object. In this example, the target is the frame property, which is a [`GRect`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect "GRect") To animate the this property, [`property_animation_create_layer_frame()`](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#property_animation_create_layer_frame "property\_animation\_create\_layer\_frame") is used, which is a convenience [`PropertyAnimation`](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md "PropertyAnimation") implementation provided by the SDK.

```
static Layer \*s\_layer;
```

Create the Layer during [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window") initialization:

```
// Create the Layers\_layer = layer\_create(some\_bounds);
```

Determine the start and end values of the [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer")'s frame. These are the 'from' and 'to' locations and sizes of the [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer") before and after the animation takes place:

```
// The start and end frames - move the Layer 40 pixels to the rightGRect start = GRect(10, 10, 20, 20);GRect finish = GRect(50, 10, 20, 20);
```

At the appropriate time, create a [`PropertyAnimation`](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md "PropertyAnimation") to animate the [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer"), specifying the `start` and `finish` values as parameters:

```
// Animate the LayerPropertyAnimation \*prop\_anim = property\_animation\_create\_layer\_frame(s\_layer, &start, &finish);
```

Configure the attributes of the [`Animation`](https://developer.repebble.com/docs/c/User_Interface/Animation.md "Animation"), such as the delay before starting, and total duration (in milliseconds):

```
// Get the AnimationAnimation \*anim = property\_animation\_get\_animation(prop\_anim);// Choose parametersconst int delay\_ms = 1000;const int duration\_ms = 500;// Configure the Animation's curve, delay, and durationanimation\_set\_curve(anim, AnimationCurveEaseOut);animation\_set\_delay(anim, delay\_ms);animation\_set\_duration(anim, duration\_ms);
```

Finally, schedule the [`Animation`](https://developer.repebble.com/docs/c/User_Interface/Animation.md "Animation") to play at the next possible opportunity (usually immediately):

```
// Play the animationanimation\_schedule(anim);
```

If the app requires knowledge of the start and end times of an [`Animation`](https://developer.repebble.com/docs/c/User_Interface/Animation.md "Animation"), it is possible to register [`AnimationHandlers`](https://developer.repebble.com/docs/c/User_Interface/Animation.md#AnimationHandlers "AnimationHandlers") to be notified of these events. The handlers should be created with the signature of these examples shown below:

```
static void anim\_started\_handler(Animation \*animation, void \*context) {APP\_LOG(APP\_LOG\_LEVEL\_DEBUG, "Animation started!");}static void anim\_stopped\_handler(Animation \*animation, bool finished, void \*context) {APP\_LOG(APP\_LOG\_LEVEL\_DEBUG, "Animation stopped!");}
```

Register the handlers with an optional third context parameter **before** scheduling the [`Animation`](https://developer.repebble.com/docs/c/User_Interface/Animation.md "Animation"):

```
// Set some handlersanimation\_set\_handlers(anim, (AnimationHandlers) {.started = anim\_started\_handler,.stopped = anim\_stopped\_handler}, NULL);
```

With the handlers registered, the start and end times of the [`Animation`](https://developer.repebble.com/docs/c/User_Interface/Animation.md "Animation") can be detected by the app and used as appropriate.

### Other Types of PropertyAnimation

In addition to [`property_animation_create_layer_frame()`](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#property_animation_create_layer_frame "property\_animation\_create\_layer\_frame"), it is also possible to animate the origin of a [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer")'s bounds using [`property_animation_create_bounds_origin()`](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#property_animation_create_bounds_origin "property\_animation\_create\_bounds\_origin"). Animation of more types of data can be achieved using custom implementations and one the following provided update implementations and the associated [getters and setters](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#property_animation_update_int16 "property\_animation\_update\_int16"):

- [`property_animation_update_int16`](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#property_animation_update_int16 "property\_animation\_update\_int16") - Animate an `int16`.
- [`property_animation_update_uint32`](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#property_animation_update_uint32 "property\_animation\_update\_uint32") - Animate a `uint32`.
- [`property_animation_update_gpoint`](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#property_animation_update_gpoint "property\_animation\_update\_gpoint") - Animate a [`GPoint`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint "GPoint").
- [`property_animation_update_grect`](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#property_animation_update_grect "property\_animation\_update\_grect") - Animate a [`GRect`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect "GRect")
- [`property_animation_update_gcolor8`](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#property_animation_update_gcolor8 "property\_animation\_update\_gcolor8") - Animate a [`GColor8`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GColor8 "GColor8").

## Custom Animation Implementations

Beyond the convenience functions provided by the SDK, apps can implement their own [`Animation`](https://developer.repebble.com/docs/c/User_Interface/Animation.md "Animation") by using custom callbacks for each stage of the animation playback process. A [`PropertyAnimation`](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md "PropertyAnimation") is an example of such an implementation.

The callbacks to implement are the `.setup`, `.update`, and `.teardown` members of an [`AnimationImplementation`](https://developer.repebble.com/docs/c/User_Interface/Animation.md#AnimationImplementation "AnimationImplementation") object. Some example implementations are shown below. It is in the `.update` callback where the value of `progress` can be used to modify the custom target of the animation. For example, some percentage of completion:

```
static void implementation\_setup(Animation \*animation) {APP\_LOG(APP\_LOG\_LEVEL\_INFO, "Animation started!");}static void implementation\_update(Animation \*animation, const AnimationProgress progress) {// Animate some completion variables\_animation\_percent = ((int)progress \* 100) / ANIMATION\_NORMALIZED\_MAX;APP\_LOG(APP\_LOG\_LEVEL\_INFO, "Animation progress: %d%%", s\_animation\_percent);}static void implementation\_teardown(Animation \*animation) {APP\_LOG(APP\_LOG\_LEVEL\_INFO, "Animation finished!");}// This needs to exist while the event loop runsstatic const AnimationImplementation s\_implementation = {.setup = implementation\_setup,.update = implementation\_update,.teardown = implementation\_teardown};
```

Once these are in place, create a new [`Animation`](https://developer.repebble.com/docs/c/User_Interface/Animation.md "Animation") , specifying the new custom implementation as a `const` object pointer at the appropriate time:

```
// Create a new AnimationAnimation \*animation = animation\_create();animation\_set\_delay(animation, 1000);animation\_set\_duration(animation, 1000);// Create the AnimationImplementationanimation\_set\_implementation(animation, &s\_implementation);// Play the Animationanimation\_schedule(animation);
```

The output of the example above will look like the snippet shown below (edited for brevity). Note the effect of the easing [`AnimationCurve`](https://developer.repebble.com/docs/c/User_Interface/Animation.md#AnimationCurve "AnimationCurve") on the progress value:

```
[13:42:33] main.c:11> Animation started!
[13:42:34] main.c:19> Animation progress: 0%
[13:42:34] main.c:19> Animation progress: 0%
[13:42:34] main.c:19> Animation progress: 0%
[13:42:34] main.c:19> Animation progress: 2%
[13:42:34] main.c:19> Animation progress: 3%
[13:42:34] main.c:19> Animation progress: 5%
[13:42:34] main.c:19> Animation progress: 7%
[13:42:34] main.c:19> Animation progress: 10%
[13:42:34] main.c:19> Animation progress: 14%
[13:42:35] main.c:19> Animation progress: 17%
[13:42:35] main.c:19> Animation progress: 21%
[13:42:35] main.c:19> Animation progress: 26%

...

[13:42:35] main.c:19> Animation progress: 85%
[13:42:35] main.c:19> Animation progress: 88%
[13:42:35] main.c:19> Animation progress: 91%
[13:42:35] main.c:19> Animation progress: 93%
[13:42:35] main.c:19> Animation progress: 95%
[13:42:35] main.c:19> Animation progress: 97%
[13:42:35] main.c:19> Animation progress: 98%
[13:42:35] main.c:19> Animation progress: 99%
[13:42:35] main.c:19> Animation progress: 99%
[13:42:35] main.c:19> Animation progress: 100%
[13:42:35] main.c:23> Animation finished!
```

## Timers

[`AppTimer`](https://developer.repebble.com/docs/c/Foundation/Timer.md "Timer") objects can be used to schedule updates to variables and objects at a later time. They can be used to implement frame-by-frame animations as an alternative to using the [`Animation`](https://developer.repebble.com/docs/c/User_Interface/Animation.md "Animation") API. They can also be used in a more general way to schedule events to occur at some point in the future (such as UI updates) while the app is open.

A thread-blocking alternative for small pauses is [`psleep()`](https://developer.repebble.com/docs/c/Foundation/Timer.md#psleep "psleep"), but this is **not** recommended for use in loops updating UI (such as a counter), or for scheduling [`AppMessage`](https://developer.repebble.com/docs/c/Foundation/AppMessage.md "AppMessage") messages, which rely on the event loop to do their work.

> Note: To create timed events in the future that persist after an app is closed, check out the [`Wakeup`](https://developer.repebble.com/docs/c/Foundation/Wakeup.md "Wakeup") API.

When a timer elapses, it will call a developer-defined [`AppTimerCallback`](https://developer.repebble.com/docs/c/Foundation/Timer.md#AppTimerCallback "AppTimerCallback"). This is where the code to be executed after the timed interval should be placed. The callback will only be called once, so use this opportunity to re-register the timer if it should repeat.

```
static void timer\_callback(void \*context) {APP\_LOG(APP\_LOG\_LEVEL\_INFO, "Timer elapsed!");}
```

Schedule the timer with a specific `delay` interval, the name of the callback to fire, and an optional context pointer:

```
const int delay\_ms = 5000;// Schedule the timerapp\_timer\_register(delay\_ms, timer\_callback, NULL);
```

If the timer may need to be cancelled or rescheduled at a later time, ensure a reference to it is kept for later use:

```
static AppTimer \*s\_timer;
```

```
// Register the timer, and keep a handle to its\_timer = app\_timer\_register(delay\_ms, timer\_callback, NULL);
```

If the timer needs to be cancelled, use the previous reference. If it has already elapsed, nothing will occur:

```
// Cancel the timerapp\_timer\_cancel(s\_timer);
```

## Sequence and Spawn Animations

The Pebble SDK also includes the capability to build up composite animations built from other [`Animation`](https://developer.repebble.com/docs/c/User_Interface/Animation.md "Animation") objects. There are two types: a sequence animation and a spawn animation.

- A sequence animation is a set of two or more other animations that are played out in **series** (one after another). For example, a pair of timed animations to show and hide a [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer").

- A spawn animation is a set of two or more other animations that are played out in **parallel**. A spawn animation acts the same as creating and starting two or more animations at the same time, but has the advantage that it can be included as part of a sequence animation.

> Note: Composite animations can be composed of other composite animations.

### Important Considerations

When incorporating an [`Animation`](https://developer.repebble.com/docs/c/User_Interface/Animation.md "Animation") into a sequence or spawn animation, there are a couple of points to note:

- Any single animation cannot appear more than once in the list of animations used to create a more complex animation.

- A composite animation assumes ownership of its component animations once it has been created.

- Once an animation has been added to a composite animation, it becomes immutable. This means it can only be read, and not written to. Attempts to modify such an animation after it has been added to a composite animation will fail.

- Once an animation has been added to a composite animation, it cannot then be used to build a different composite animation.

### Creating a Sequence Animation

To create a sequence animation, first create the component [`Animation`](https://developer.repebble.com/docs/c/User_Interface/Animation.md "Animation") objects that will be used to build it.

```
// Create the first AnimationPropertyAnimation \*prop\_anim = property\_animation\_create\_layer\_frame(s\_layer, &start, &finish);Animation \*animation\_a = property\_animation\_get\_animation(prop\_anim);// Set some propertiesanimation\_set\_delay(animation\_a, 1000);animation\_set\_duration(animation\_a, 500);// Clone the first, modify the duration and reverse it.Animation \*animation\_b = animation\_clone(animation\_a);animation\_set\_reverse(animation\_b, true);animation\_set\_duration(animation\_b, 1000);
```

Use these component animations to create the sequence animation. You can either specify the components as a list or pass an array. Both approaches are shown below.

#### Using a List

You can specify up to 20 [`Animation`](https://developer.repebble.com/docs/c/User_Interface/Animation.md "Animation") objects as parameters to `animation_sequence_create()`. The list must always be terminated with `NULL` to mark the end.

```
// Create the sequenceAnimation \*sequence = animation\_sequence\_create(animation\_a, animation\_b, NULL);// Play the sequenceanimation\_schedule(sequence);
```

#### Using an Array

You can also specify the component animations using a dynamically allocated array. Give this to `animation_sequence_create_from_array()` along with the size of the array.

```
const uint32\_t array\_length = 2;// Create the arrayAnimation \*\*arr = (Animation\*\*)malloc(array\_length \* sizeof(Animation\*));arr[0] = animation\_a;arr[1] = animation\_b;// Create the sequence, set to loop foreverAnimation \*sequence = animation\_sequence\_create\_from\_array(arr, array\_length);animation\_set\_play\_count(sequence, ANIMATION\_DURATION\_INFINITE);// Play the sequenceanimation\_schedule(sequence);// Destroy the arrayfree(arr);
```

### Creating a Spawn Animation

Creating a spawn animation is done in a very similiar way to a sequence animation. The animation is built up from component animations which are then all started at the same time. This simplifies the task of precisely timing animations that are designed to coincide.

The first step is the same as for sequence animations, which is to create a number of component animations to be spawned together.

```
// Create the first animationAnimation \*animation\_a = animation\_create();animation\_set\_duration(animation\_a, 1000);// Clone the first, modify the duration and reverse it.Animation \*animation\_b = animation\_clone(animation\_a);animation\_set\_reverse(animation\_b, true);animation\_set\_duration(animation\_b, 300);
```

Next, the spawn animation is created in a similar manner to the sequence animation with a `NULL` terminated list of parameters:

```
// Create the spawn animationAnimation \*spawn = animation\_spawn\_create(animation\_a, animation\_b, NULL);// Play the animationanimation\_schedule(spawn);
```

Alternatively the spawn animation can be created with an array of [`Animation`](https://developer.repebble.com/docs/c/User_Interface/Animation.md "Animation") objects.

```
const uint32\_t array\_length = 2;// Create the arrayAnimation \*\*arr = (Animation\*\*)malloc(array\_length \* sizeof(Animation\*));arr[0] = animation\_a;arr[1] = animation\_b;// Create the sequence and set the play count to 3Animation \*spawn = animation\_spawn\_create\_from\_array(arr, array\_length);animation\_set\_play\_count(spawn, 3);// Play the spawn animationanimation\_schedule(spawn);// Destroy the arrayfree(arr);
```


---


---

# Drawing Primitives, Images and Text

Source: https://developer.repebble.com/guides/graphics-and-animations/drawing-primitives-images-and-text/

While [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer") types such as [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer") and [`BitmapLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/BitmapLayer.md "BitmapLayer") allow easy rendering of text and bitmaps, more precise drawing can be achieved through the use of the [`Graphics Context`](https://developer.repebble.com/docs/c/Graphics/Graphics_Context.md "Graphics Context") APIs. Custom drawing of primitive shapes such as line, rectangles, and circles is also supported. Clever use of these functions can remove the need to pre-prepare bitmap images for many UI elements and icons.

## Obtaining a Drawing Context

All custom drawing requires a [`GContext`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GContext "GContext") instance. These cannot be created, and are only available inside a [`LayerUpdateProc`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#LayerUpdateProc "LayerUpdateProc"). This update procedure is simply a function that is called when a [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer") is to be rendered, and is defined by the developer as opposed to the system. For example, a [`BitmapLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/BitmapLayer.md "BitmapLayer") is simply a [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer") with a [`LayerUpdateProc`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#LayerUpdateProc "LayerUpdateProc") abstracted away for convenience by the SDK.

First, create the [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer") that will have a custom drawing procedure:

```
static Layer \*s\_canvas\_layer;
```

Allocate the [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer") during [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window") creation:

```
GRect bounds = layer\_get\_bounds(window\_get\_root\_layer(window));// Create canvas layers\_canvas\_layer = layer\_create(bounds);
```

Next, define the [`LayerUpdateProc`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#LayerUpdateProc "LayerUpdateProc") according to the function specification:

```
static void canvas\_update\_proc(Layer \*layer, GContext \*ctx) {// Custom drawing happens here!}
```

Assign this procedure to the canvas layer and add it to the [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window") to make it visible:

```
// Assign the custom drawing procedurelayer\_set\_update\_proc(s\_canvas\_layer, canvas\_update\_proc);// Add to Windowlayer\_add\_child(window\_get\_root\_layer(window), s\_canvas\_layer);
```

From now on, every time the [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer") needs to be redrawn (for example, if other layer geometry changes), the [`LayerUpdateProc`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#LayerUpdateProc "LayerUpdateProc") will be called to allow the developer to draw it. It can also be explicitly marked for redrawing at the next opportunity:

```
// Redraw this as soon as possiblelayer\_mark\_dirty(s\_canvas\_layer);
```

## Drawing Primitive Shapes

The [`Graphics Context`](https://developer.repebble.com/docs/c/Graphics/Graphics_Context.md "Graphics Context") API allows drawing and filling of lines, rectangles, circles, and arbitrary paths. For each of these, the colors of the output can be set using the appropriate function:

```
// Set the line colorgraphics\_context\_set\_stroke\_color(ctx, GColorRed);// Set the fill colorgraphics\_context\_set\_fill\_color(ctx, GColorBlue);
```

In addition, the stroke width and antialiasing mode can also be changed:

```
// Set the stroke width (must be an odd integer value)graphics\_context\_set\_stroke\_width(ctx, 5);// Disable antialiasing (enabled by default where available)graphics\_context\_set\_antialiased(ctx, false);
```

### Lines

Drawing a simple line requires only the start and end positions, expressed as [`GPoint`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint "GPoint") values:

```
GPoint start = GPoint(10, 10);GPoint end = GPoint(40, 60);// Draw a linegraphics\_draw\_line(ctx, start, end);
```

### Rectangles

Drawing a rectangle requires a bounding [`GRect`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect "GRect"), as well as other parameters if it is to be filled:

```
GRect rect\_bounds = GRect(10, 10, 40, 60);// Draw a rectanglegraphics\_draw\_rect(ctx, rect\_bounds);// Fill a rectangle with rounded cornersint corner\_radius = 10;graphics\_fill\_rect(ctx, rect\_bounds, corner\_radius, GCornersAll);
```

It is also possible to draw a rounded unfilled rectangle:

```
// Draw outline of a rounded rectanglegraphics\_draw\_round\_rect(ctx, rect\_bounds, corner\_radius);
```

### Circles

Drawing a circle requries its center [`GPoint`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint "GPoint") and radius:

```
GPoint center = GPoint(25, 25);uint16\_t radius = 50;// Draw the outline of a circlegraphics\_draw\_circle(ctx, center, radius);// Fill a circlegraphics\_fill\_circle(ctx, center, radius);
```

In addition, it is possble to draw and fill arcs. In these cases, the [`GOvalScaleMode`](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md#GOvalScaleMode "GOvalScaleMode") determines how the shape is adjusted to fill the rectangle, and the cartesian angle values are transformed to preserve accuracy:

```
int32\_t angle\_start = DEG\_TO\_TRIGANGLE(0);int32\_t angle\_end = DEG\_TO\_TRIGANGLE(45);// Draw an arcgraphics\_draw\_arc(ctx, rect\_bounds, GOvalScaleModeFitCircle, angle\_start, angle\_end);
```

Lastly, a filled circle with a sector removed can also be drawn in a similar manner. The value of `inset_thickness` determines the inner inset size that is removed from the full circle:

```
uint16\_t inset\_thickness = 10; // Fill a radial section of a circlegraphics\_fill\_radial(ctx, rect\_bounds, GOvalScaleModeFitCircle, inset\_thickness,angle\_start, angle\_end);
```

For more guidance on using round elements in apps, watch the presentation given at the 2015 Developer Retreat on [developing for Pebble Time Round](https://www.youtube.com/watch?v=3a1V4n9HDvY).

## Bitmaps

Manually drawing [`GBitmap`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GBitmap "GBitmap") images with the [`Graphics Context`](https://developer.repebble.com/docs/c/Graphics/Graphics_Context.md "Graphics Context") API is a simple task, and has much in common with the alternative approach of using a [`BitmapLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/BitmapLayer.md "BitmapLayer") (which provides additional convenience funcionality).

The first step is to load the image data from resources (read [_Images_](https://developer.repebble.com/guides/app-resources/images.md) to learn how to include images in a Pebble project):

```
static GBitmap \*s\_bitmap;
```

```
// Load the image datas\_bitmap = gbitmap\_create\_with\_resource(RESOURCE\_ID\_EXAMPLE\_IMAGE);
```

When the appropriate [`LayerUpdateProc`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#LayerUpdateProc "LayerUpdateProc") is called, draw the image inside the desired rectangle:

> Note: Unlike [`BitmapLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/BitmapLayer.md "BitmapLayer"), the image will be drawn relative to the [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer")'s origin, and not centered.

```
// Get the bounds of the imageGRect bitmap\_bounds = gbitmap\_get\_bounds(s\_bitmap);// Set the compositing mode (GCompOpSet is required for transparency)graphics\_context\_set\_compositing\_mode(ctx, GCompOpSet);// Draw the imagegraphics\_draw\_bitmap\_in\_rect(ctx, s\_bitmap, bitmap\_bounds);
```

Once the image is no longer needed (i.e.: the app is exiting), free the data:

```
// Destroy the image datagbitmap\_destroy(s\_bitmap);
```

## Drawing Text

Similar to the [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer") UI component, a [`LayerUpdateProc`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#LayerUpdateProc "LayerUpdateProc") can also be used to draw text. Advantages can include being able to draw in multiple fonts with only one [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer") and combining text with other drawing operations.

The first operation to perform inside the [`LayerUpdateProc`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#LayerUpdateProc "LayerUpdateProc") is to get or load the font to be used for drawing and set the text's color:

```
// Load the fontGFont font = fonts\_get\_system\_font(FONT\_KEY\_GOTHIC\_24\_BOLD);// Set the colorgraphics\_context\_set\_text\_color(ctx, GColorBlack);
```

Next, determine the bounds that will guide the text's position and overflow behavior. This can either be the size of the [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer"), or a more precise bounds of the text itself. This information can be useful for drawing multiple text items after one another with automatic spacing.

```
char \*text = "Example test string for the Developer Website guide!";// Determine a reduced bounding boxGRect layer\_bounds = layer\_get\_bounds(layer);GRect bounds = GRect(layer\_bounds.origin.x, layer\_bounds.origin.y,layer\_bounds.size.w / 2, layer\_bounds.size.h);// Calculate the size of the text to be drawn, with restricted spaceGSize text\_size = graphics\_text\_layout\_get\_content\_size(text, font, bounds,GTextOverflowModeWordWrap, GTextAlignmentCenter);
```

Finally, the text can be drawn into the appropriate bounding rectangle:

```
// Draw the textgraphics\_draw\_text(ctx, text, font, bounds, GTextOverflowModeWordWrap, GTextAlignmentCenter, NULL);
```


---


---

# Framebuffer Graphics

Source: https://developer.repebble.com/guides/graphics-and-animations/framebuffer-graphics/

In the context of a Pebble app, the framebuffer is the data region used to store the contents of the what is shown on the display. Using the [`Graphics Context`](https://developer.repebble.com/docs/c/Graphics/Graphics_Context.md "Graphics Context") API allows developers to draw primitive shapes and text, but at a slower speed and with a restricted set of drawing patterns. Getting direct access to the framebuffer allows arbitrary transforms, special effects, and other modifications to be applied to the display contents, and allows drawing at a much greater speed than standard SDK APIs.

## Accessing the Framebuffer

Access to the framebuffer can only be obtained during a [`LayerUpdateProc`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#LayerUpdateProc "LayerUpdateProc"), when redrawing is taking place. When the time comes to update the associated [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer"), the framebuffer can be obtained as a [`GBitmap`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GBitmap "GBitmap"):

```
static void layer\_update\_proc(Layer \*layer, GContext \*ctx) {// Get the framebufferGBitmap \*fb = graphics\_capture\_frame\_buffer(ctx);// Manipulate the image data...// Finally, release the framebuffergraphics\_release\_frame\_buffer(ctx, fb);}
```

> Note: Once obtained, the framebuffer **must** be released back to the app so that it may continue drawing.

The format of the data returned will vary by platform, as will the representation of a single pixel, shown in the table below.

| Platform | Framebuffer Bitmap Format | Pixel Format |
| --- | --- | --- |
| Aplite | [`GBitmapFormat1Bit`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GBitmapFormat1Bit "GBitmapFormat1Bit") | One bit (black or white) |
| Basalt | [`GBitmapFormat8Bit`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GBitmapFormat8Bit "GBitmapFormat8Bit") | One byte (two bits per color) |
| Chalk | [`GBitmapFormat8BitCircular`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GBitmapFormat8BitCircular "GBitmapFormat8BitCircular") | One byte (two bits per color) |
| Diorite | [`GBitmapFormat1Bit`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GBitmapFormat1Bit "GBitmapFormat1Bit") | One bit (black or white) |
| Flint | [`GBitmapFormat1Bit`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GBitmapFormat1Bit "GBitmapFormat1Bit") | One bit (black or white) |
| Emery | [`GBitmapFormat8Bit`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GBitmapFormat8Bit "GBitmapFormat8Bit") | One byte (two bits per color) |
| Gabbro | [`GBitmapFormat8BitCircular`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GBitmapFormat8BitCircular "GBitmapFormat8BitCircular") | One byte (two bits per color) |

Gabbro reports [`GBitmapFormat8BitCircular`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GBitmapFormat8BitCircular "GBitmapFormat8BitCircular") like Chalk, but its rows are not packed: the framebuffer is a full 260 x 260 byte rectangle, every row starts 260 bytes after the previous one, and only the `min_x` to `max_x` range of each row is inside the circle. Apps built for Chalk and run on Gabbro get the packed 180 x 180 Chalk layout instead. On both platforms [`gbitmap_get_bytes_per_row()`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#gbitmap_get_bytes_per_row "gbitmap\_get\_bytes\_per\_row") returns 0 for this format, so always use [`gbitmap_get_data_row_info()`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#gbitmap_get_data_row_info "gbitmap\_get\_data\_row\_info") to address pixels rather than a fixed stride.

## Modifying the Framebuffer Data

Once the framebuffer has been captured, the underlying data can be manipulated on a row-by-row or even pixel-by-pixel basis. This data region can be obtained using [`gbitmap_get_data()`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#gbitmap_get_data "gbitmap\_get\_data"), but the recommended approach is to make use of [`gbitmap_get_data_row_info()`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#gbitmap_get_data_row_info "gbitmap\_get\_data\_row\_info") objects to cater for framebuffer formats (such as [`GBitmapFormat8BitCircular`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GBitmapFormat8BitCircular "GBitmapFormat8BitCircular") on Chalk) where not every row is of the same width. The [`GBitmapDataRowInfo`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GBitmapDataRowInfo "GBitmapDataRowInfo") object helps with this by providing a `min_x` and `max_x` value for each `y` used to build it. Using it on platforms with a regular rectangular framebuffer is still safe — `min_x` and `max_x` will simply span the full row width.

To iterate over all rows and columns, safely avoiding those with irregular start and end indices, use two nested loops as shown below. The implementation of `set_pixel_color()` is shown in [_Getting and Setting Pixels_](#getting-and-setting-pixels):

> Note: it is only necessary to call [`gbitmap_get_data_row_info()`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#gbitmap_get_data_row_info "gbitmap\_get\_data\_row\_info") once per row. Calling it more often (such as for every pixel) will incur a sigificant speed penalty.

```
GRect bounds = layer\_get\_bounds(layer);// Iterate over all rowsfor(int y = 0; y \< bounds.size.h; y++) {// Get this row's range and dataGBitmapDataRowInfo info = gbitmap\_get\_data\_row\_info(fb, y);// Iterate over all visible columnsfor(int x = info.min\_x; x \<= info.max\_x; x++) {// Manipulate the pixel at x,y...const GColor random\_color = (GColor){ .argb = rand() % 255 };// ...to be a random colorset\_pixel\_color(info, GPoint(x, y), random\_color);}}
```

## Getting and Setting Pixels

To modify a pixel's value, simply set a new value at the appropriate position in the `data` field of that row's [`GBitmapDataRowInfo`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GBitmapDataRowInfo "GBitmapDataRowInfo") object. This will modify the underlying data, and update the display once the frame buffer is released.

This process will be different depending on the [`GBitmapFormat`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GBitmapFormat "GBitmapFormat") of the captured framebuffer. On a color platform, each pixel is stored as a single byte. However, on black and white platforms this will be one bit per byte. Using [`memset()`](https://developer.repebble.com/docs/c/Standard_C/Memory.md#memset "memset") to read or modify the correct pixel on a black and white display requires a bit more logic, shown below:

```
static GColor get\_pixel\_color(GBitmapDataRowInfo info, GPoint point) {#if defined(PBL\_COLOR)// Read the single byte color pixelreturn (GColor){ .argb = info.data[point.x] };#elif defined(PBL\_BW)// Read the single bit of the correct byteuint8\_t byte = point.x / 8;uint8\_t bit = point.x % 8; return byte\_get\_bit(&info.data[byte], bit) ? GColorWhite : GColorBlack;#endif}
```

Setting a pixel value is achieved in much the same way, with different logic depending on the format of the framebuffer on each platform:

```
static void set\_pixel\_color(GBitmapDataRowInfo info, GPoint point, GColor color) {#if defined(PBL\_COLOR)// Write the pixel's byte colormemset(&info.data[point.x], color.argb, 1);#elif defined(PBL\_BW)// Find the correct byte, then set the appropriate bituint8\_t byte = point.x / 8;uint8\_t bit = point.x % 8; byte\_set\_bit(&info.data[byte], bit, gcolor\_equal(color, GColorWhite) ? 1 : 0);#endif}
```

The `byte_get_bit()` and `byte_set_bit()` implementations are shown here for convenience:

```
static bool byte\_get\_bit(uint8\_t \*byte, uint8\_t bit) {return ((\*byte) \>\> bit) & 1;}static void byte\_set\_bit(uint8\_t \*byte, uint8\_t bit, uint8\_t value) {\*byte ^= (-value ^ \*byte) & (1 \<\< bit);}
```

## Learn More

To see an example of what can be achieved with direct access to the framebuffer and learn more about the underlying principles, watch the [talk given at the 2014 Developer Retreat](https://www.youtube.com/watch?v=lYoHh19RNy4).


---


---

# Graphics and Animations

Source: https://developer.repebble.com/guides/graphics-and-animations/

The Pebble SDK allows drawing of many types of graphics in apps. Using the [`Graphics Context`](https://developer.repebble.com/docs/c/Graphics/Graphics_Context.md "Graphics Context"), [`GBitmap`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GBitmap "GBitmap"), [`GDrawCommand`](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand "GDrawCommand") and [`Framebuffer`](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md#graphics_capture_frame_buffer "graphics\_capture\_frame\_buffer") APIs gives developers complete control over the contents of the display, and also can be used to complement UI created with the various types of [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer") available to enable more complex UI layouts.

Both image-based and property-based animations are available, as well as scheduling regular updates to UI components with [`Timer`](https://developer.repebble.com/docs/c/Foundation/Timer.md "Timer") objects. Creative use of [`Animation`](https://developer.repebble.com/docs/c/User_Interface/Animation.md "Animation") and [`PropertyAnimation`](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md "PropertyAnimation") can help to delight and engage users, as well as highlight important information inside apps.

## Contents

- [**Animations**](https://developer.repebble.com/guides/graphics-and-animations/animations.md) - How to use Animations and Timers to add life to your app.

- [**Drawing Primitives, Images and Text**](https://developer.repebble.com/guides/graphics-and-animations/drawing-primitives-images-and-text.md) - How to draw primitive shapes, image, and text onto the Graphics Context.

- [**Framebuffer Graphics**](https://developer.repebble.com/guides/graphics-and-animations/framebuffer-graphics.md) - How to perform advanced drawing using direct framebuffer access.

- [**Vector Graphics**](https://developer.repebble.com/guides/graphics-and-animations/vector-graphics.md) - How to draw simple images using vector images, instead of bitmaps.


---


---

# Vector Graphics

Source: https://developer.repebble.com/guides/graphics-and-animations/vector-graphics/

This is an overview of drawing vector images using Pebble Draw Command files. See the [_Vector Animations_](https://developer.repebble.com/tutorials/advanced/vector-animations.md) tutorial for more information.

## Vector Graphics on Pebble

As opposed to bitmaps which contain data for every pixel to be drawn, a vector file contains only instructions about points contained in the image and how to draw lines connecting them up. Instructions such as fill color, stroke color, and stroke width are also included.

Vector images on Pebble are implemented using the [`Draw Commands`](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md "Draw Commands") API, which allows apps to load and display PDC (Pebble Draw Command) images and sequences that contain sets of these instructions. An example is the weather icon used in weather timeline pins. The benefit of using vector graphics for this icon is that is allows the image to stretch in the familiar manner as it moves between the timeline view and the pin detail view:

![weather](https://developer.repebble.com/assets/images/tutorials/advanced/weather.png)

The main benefits of vectors over bitmaps for simple images and icons are:

- Smaller resource size - instructions for joining points are less memory expensive than per-pixel bitmap data.

- Flexible rendering - vector images can be rendered as intended, or manipulated at runtime to move the individual points around. This allows icons to appear more organic and life-like than static PNG images. Scaling and distortion is also made possible.

However, there are also some drawbacks to choosing vector images in certain cases:

- Vector files require more specialized tools to create than bitmaps, and so are harder to produce.

- Complicated vector files may take more time to render than if they were simply drawn per-pixel as a bitmap, depending on the drawing implementation.

## Creating Compatible Files

The file format of vector image files on Pebble is the PDC (Pebble Draw Command) format, which includes all the instructions necessary to allow drawing of vectors. These files are created from compatible SVG (Scalar Vector Graphics) files. Read [_Converting SVG to PDC_](https://developer.repebble.com/guides/app-resources/converting-svg-to-pdc.md) for more information.

 Pebble Draw Command files can only be used from app resources, and cannot be created at runtime. 

## Drawing Vector Graphics

Add the PDC file to the project resources in `package.json` with the 'type' field to `raw`:

```
"media": [{"type": "raw","name": "EXAMPLE\_IMAGE","file": "example\_image.pdc"}]
```

Drawing a Pebble Draw Command image is just as simple as drawing a normal PNG image to a graphics context, requiring only one draw call. First, load the `.pdc` file from resources as shown below.

First, declare a pointer of type [`GDrawCommandImage`](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandImage "GDrawCommandImage") at the top of the file:

```
static GDrawCommandImage \*s\_command\_image;
```

Create and assign the [`GDrawCommandImage`](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandImage "GDrawCommandImage") in `init()`, before calling `window_stack_push()`:

```
// Create the object from resource files\_command\_image = gdraw\_command\_image\_create\_with\_resource(RESOURCE\_ID\_EXAMPLE\_IMAGE);
```

Next, define the [`LayerUpdateProc`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#LayerUpdateProc "LayerUpdateProc") that will be used to draw the PDC image:

```
static void update\_proc(Layer \*layer, GContext \*ctx) {// Set the origin offset from the context for drawing the imageGPoint origin = GPoint(10, 20);// Draw the GDrawCommandImage to the GContextgdraw\_command\_image\_draw(ctx, s\_command\_image, origin);}
```

Next, create a [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer") to display the image:

```
static Layer \*s\_canvas\_layer;
```

Assign the [`LayerUpdateProc`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#LayerUpdateProc "LayerUpdateProc") that will do the rendering to the canvas [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer") and add it to the desired [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window") during `window_load()`:

```
// Create the canvas Layers\_canvas\_layer = layer\_create(GRect(30, 30, bounds.size.w, bounds.size.h));// Set the LayerUpdateProclayer\_set\_update\_proc(s\_canvas\_layer, update\_proc);// Add to parent Windowlayer\_add\_child(window\_layer, s\_canvas\_layer);
```

Finally, don't forget to free the memory used by the sub-components of the [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window") in `main_window_unload()`:

```
// Destroy the canvas Layerlayer\_destroy(s\_canvas\_layer);// Destroy the PDC imagegdraw\_command\_image\_destroy(s\_command\_image);
```

When run, the PDC image will be loaded, and rendered in the [`LayerUpdateProc`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#LayerUpdateProc "LayerUpdateProc"). To put the image into contrast, optionally change the [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window") background color after `window_create()`:

```
window\_set\_background\_color(s\_main\_window, GColorBlueMoon);
```

The result will look similar to the example shown below.

![weather-image](https://developer.repebble.com/assets/images/tutorials/advanced/weather-image.png)


---


---

# Layers

Source: https://developer.repebble.com/guides/user-interfaces/layers/

The [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer") and associated subclasses (such as [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer") and [`BitmapLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/BitmapLayer.md "BitmapLayer")) form the foundation of the UI for every Pebble watchapp or watchface, and are added to a [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window") to construct the UI's design. Each [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer") type contains at least three basic elements:

- Frame - contains the position and dimensions of the [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer"), relative to the parent object.

- Bounds - contains the drawable bounding box within the frame. This allows only a portion of the layer to be visible, and is relative to the [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer") frame.

- Update procedure - the function that performs the drawing whenever the [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer") is rendered. The subclasses implement a convenience update procedure with additional data to achieve their specialization.

## Layer Hierarchy

Every app must consist of at least one [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window") in order to successfully launch. Mutiple [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer") objects are added as children of the [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window"), which itself contains a [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer") known as the 'root layer'. When the [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window") is rendered, each child [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer") is rendered in the order in which they were added. For example:

```
static Window \*s\_main\_window;static BitmapLayer \*s\_background\_layer;static TextLayer \*s\_time\_layer;
```

```
// Get the Window's root layerLayer \*root\_layer = window\_get\_root\_layer(s\_main\_window);/\* set up BitmapLayer and TextLayer \*/// Add the background layer first, so that it is drawn behind the timelayer\_add\_child(root\_layer, bitmap\_layer\_get\_layer(s\_background\_layer));// Add the time layer secondlayer\_add\_child(root\_layer, text\_layer\_get\_layer(s\_time\_layer));
```

Once added to a [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window"), the ordering of each [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer") cannot be modified, but one can be placed at the front by removing and re-adding it to the hierarchy:

```
// Bring a layer to the frontlayer\_remove\_from\_parent(s\_some\_layer);layer\_add\_child(root\_layer, s\_some\_layer);
```

## Update Procedures

For creating custom drawing implementations, the basic [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer") update procedure can be reassigned to one created by a developer. This takes the form of a [`LayerUpdateProc`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#LayerUpdateProc "LayerUpdateProc"), and provides a [`GContext`](https://developer.repebble.com/docs/c/Graphics/Graphics_Context.md "Graphics Context") object which can be used for drawing primitive shapes, paths, text, and images.

> Note: See [_Graphics and Animations_](https://developer.repebble.com/guides/graphics-and-animations.md) for more information on drawing with the graphics context.

```
static void layer\_update\_proc(Layer \*layer, GContext \*ctx) {// Custom drawing happens here}
```

This function must then be assigned to the [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer") that will be drawn with it:

```
// Set this Layer's update procedurelayer\_set\_update\_proc(s\_some\_layer, layer\_update\_proc);
```

The update procedure will be called every time the [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer") must be redrawn. This is typically when any other [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer") requests a redraw, the [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window") is shown/hidden, the hierarchy changes, or a modal (such as a notification) appears. The [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer") can also be manually marked as 'dirty', and will be redrawn at the next opportunity (usually immediately):

```
// Request a redrawlayer\_mark\_dirty(s\_some\_layer);
```

## Layer Subclasses

For convenience, there are multiple subclasses of [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer") included in the Pebble SDK to allow developers to easily construct their app's UI. Each should be created when the [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window") is loading (using the `.load` [`WindowHandler`](https://developer.repebble.com/docs/c/User_Interface/Window.md#WindowHandler "WindowHandler")) and destroyed when it is unloading (using the `.unload` [`WindowHandler`](https://developer.repebble.com/docs/c/User_Interface/Window.md#WindowHandler "WindowHandler")).

These are briefly outlined below, alongside a simple usage example split into three code snippets - the element declarations, the setup procedure, and the teardown procedure.

### TextLayer

The [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer") is the most commonly used subclass of [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer"), and allows apps to render text using any available font, with built-in behavior to handle text color, line wrapping, alignment, etc.

```
static TextLayer \*s\_text\_layer;
```

```
// Create a TextLayers\_text\_layer = text\_layer\_create(bounds);// Set some propertiestext\_layer\_set\_text\_color(s\_text\_layer, GColorWhite);text\_layer\_set\_background\_color(s\_text\_layer, GColorBlack);text\_layer\_set\_overflow\_mode(s\_text\_layer, GTextOverflowModeWordWrap);text\_layer\_set\_alignment(s\_text\_layer, GTextAlignmentCenter);// Set the text showntext\_layer\_set\_text(s\_text\_layer, "Hello, World!");// Add to the Windowlayer\_add\_child(root\_layer, text\_layer\_get\_layer(s\_text\_layer));
```

```
// Destroy the TextLayertext\_layer\_destroy(s\_text\_layer);
```

### BitmapLayer

The [`BitmapLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/BitmapLayer.md "BitmapLayer") provides an easy way to show images loaded into [`GBitmap`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GBitmap "GBitmap") objects from an image resource. Images shown using a [`BitmapLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/BitmapLayer.md "BitmapLayer") are automatically centered within the bounds provided to [`bitmap_layer_create()`](https://developer.repebble.com/docs/c/User_Interface/Layers/BitmapLayer.md#bitmap_layer_create "bitmap\_layer\_create"). Read [_Images_](https://developer.repebble.com/guides/app-resources/images.md) to learn more about using image resources in apps.

> Note: PNG images with transparency should use `bitmap` resource type, and use the [`GCompOpSet`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GCompOpSet "GCompOpSet") compositing mode when being displayed, as shown below.

```
static BitmapLayer \*s\_bitmap\_layer;static GBitmap \*s\_bitmap;
```

```
// Load the images\_bitmap = gbitmap\_create\_with\_resource(RESOURCE\_ID\_EXAMPLE\_IMAGE);// Create a BitmapLayers\_bitmap\_layer = bitmap\_layer\_create(bounds);// Set the bitmap and compositing modebitmap\_layer\_set\_bitmap(s\_bitmap\_layer, s\_bitmap);bitmap\_layer\_set\_compositing\_mode(s\_bitmap\_layer, GCompOpSet);// Add to the Windowlayer\_add\_child(root\_layer, bitmap\_layer\_get\_layer(s\_bitmap\_layer));
```

```
// Destroy the BitmapLayerbitmap\_layer\_destroy(s\_bitmap\_layer);
```

### StatusBarLayer

If a user needs to see the current time inside an app (instead of exiting to the watchface), the [`StatusBarLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/StatusBarLayer.md "StatusBarLayer") component can be used to display this information at the top of the [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window"). Colors and separator display style can be customized.

```
static StatusBarLayer \*s\_status\_bar;
```

```
// Create the StatusBarLayers\_status\_bar = status\_bar\_layer\_create();// Set propertiesstatus\_bar\_layer\_set\_colors(s\_status\_bar, GColorBlack, GColorBlueMoon);status\_bar\_layer\_set\_separator\_mode(s\_status\_bar, StatusBarLayerSeparatorModeDotted);// Add to Windowlayer\_add\_child(root\_layer, status\_bar\_layer\_get\_layer(s\_status\_bar));
```

```
// Destroy the StatusBarLayerstatus\_bar\_layer\_destroy(s\_status\_bar);
```

### MenuLayer

The [`MenuLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md "MenuLayer") allows the user to scroll a list of options using the Up and Down buttons, and select an option to trigger an action using the Select button. It differs from the other [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer") subclasses in that it makes use of a number of [`MenuLayerCallbacks`](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuLayerCallbacks "MenuLayerCallbacks") to allow the developer to fully control how it renders and behaves. Some minimum example callbacks are shown below:

```
static MenuLayer \*s\_menu\_layer;
```

```
static uint16\_t get\_num\_rows\_callback(MenuLayer \*menu\_layer, uint16\_t section\_index, void \*context) {const uint16\_t num\_rows = 5;return num\_rows;}static void draw\_row\_callback(GContext \*ctx, const Layer \*cell\_layer, MenuIndex \*cell\_index, void \*context) {static char s\_buff[16];snprintf(s\_buff, sizeof(s\_buff), "Row %d", (int)cell\_index-\>row);// Draw this row's indexmenu\_cell\_basic\_draw(ctx, cell\_layer, s\_buff, NULL, NULL);}static int16\_t get\_cell\_height\_callback(struct MenuLayer \*menu\_layer, MenuIndex \*cell\_index, void \*context) {const int16\_t cell\_height = 44;return cell\_height;}static void select\_callback(struct MenuLayer \*menu\_layer, MenuIndex \*cell\_index, void \*context) {// Do something in response to the button press}
```

```
// Create the MenuLayers\_menu\_layer = menu\_layer\_create(bounds);// Let it receive click eventsmenu\_layer\_set\_click\_config\_onto\_window(s\_menu\_layer, window);// Set the callbacks for behavior and renderingmenu\_layer\_set\_callbacks(s\_menu\_layer, NULL, (MenuLayerCallbacks) {.get\_num\_rows = get\_num\_rows\_callback,.draw\_row = draw\_row\_callback,.get\_cell\_height = get\_cell\_height\_callback,.select\_click = select\_callback,});// Add to the Windowlayer\_add\_child(root\_layer, menu\_layer\_get\_layer(s\_menu\_layer));
```

```
// Destroy the MenuLayermenu\_layer\_destroy(s\_menu\_layer);
```

### ScrollLayer

The [`ScrollLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md "ScrollLayer") provides an easy way to use the Up and Down buttons to scroll large content that does not all fit onto the screen at the same time. The usage of this type differs from the others in that the [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer") objects that are scrolled are added as children of the [`ScrollLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md "ScrollLayer"), which is then in turn added as a child of the [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window").

The [`ScrollLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md "ScrollLayer") frame is the size of the 'viewport', while the content size determines how far the user can scroll in each direction. The example below shows a [`ScrollLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md "ScrollLayer") scrolling some long text, the total size of which is calculated with [`graphics_text_layout_get_content_size()`](https://developer.repebble.com/docs/c/Graphics/Drawing_Text.md#graphics_text_layout_get_content_size "graphics\_text\_layout\_get\_content\_size") and used as the [`ScrollLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md "ScrollLayer") content size.

> Note: The scrolled [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer") frame is relative to that of its parent, the [`ScrollLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md "ScrollLayer").

```
static TextLayer \*s\_text\_layer;static ScrollLayer \*s\_scroll\_layer;
```

```
GFont font = fonts\_get\_system\_font(FONT\_KEY\_GOTHIC\_28\_BOLD);// Find the bounds of the scrolling textGRect shrinking\_rect = GRect(0, 0, bounds.size.w, 2000);char \*text = "Example text that is really really really really really \ really really really really really really long";GSize text\_size = graphics\_text\_layout\_get\_content\_size(text, font, shrinking\_rect, GTextOverflowModeWordWrap, GTextAlignmentLeft);GRect text\_bounds = bounds;text\_bounds.size.h = text\_size.h;// Create the TextLayers\_text\_layer = text\_layer\_create(text\_bounds);text\_layer\_set\_overflow\_mode(s\_text\_layer, GTextOverflowModeWordWrap);text\_layer\_set\_font(s\_text\_layer, font);text\_layer\_set\_text(s\_text\_layer, text);// Create the ScrollLayers\_scroll\_layer = scroll\_layer\_create(bounds);// Set the scrolling content sizescroll\_layer\_set\_content\_size(s\_scroll\_layer, text\_size);// Let the ScrollLayer receive click eventsscroll\_layer\_set\_click\_config\_onto\_window(s\_scroll\_layer, window);// Add the TextLayer as a child of the ScrollLayerscroll\_layer\_add\_child(s\_scroll\_layer, text\_layer\_get\_layer(s\_text\_layer));// Add the ScrollLayer as a child of the Windowlayer\_add\_child(root\_layer, scroll\_layer\_get\_layer(s\_scroll\_layer));
```

```
// Destroy the ScrollLayer and TextLayerscroll\_layer\_destroy(s\_scroll\_layer);text\_layer\_destroy(s\_text\_layer);
```

### ActionBarLayer

The [`ActionBarLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/ActionBarLayer.md "ActionBarLayer") allows apps to use the familiar black right-hand bar, featuring icons denoting the action that will occur when each button on the right hand side is pressed. For example, 'previous track', 'more actions', and 'next track' in the built-in Music app.

For three or fewer actions, the [`ActionBarLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/ActionBarLayer.md "ActionBarLayer") can be more appropriate than a [`MenuLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md "MenuLayer") for presenting the user with a list of actionable options. Each action's icon must also be loaded into a [`GBitmap`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GBitmap "GBitmap") object from app resources. The example below demonstrates show to set up an [`ActionBarLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/ActionBarLayer.md "ActionBarLayer") showing an up, down, and checkmark icon for each of the buttons.

```
static ActionBarLayer \*s\_action\_bar;static GBitmap \*s\_up\_bitmap, \*s\_down\_bitmap, \*s\_check\_bitmap;
```

```
// Load icon bitmapss\_up\_bitmap = gbitmap\_create\_with\_resource(RESOURCE\_ID\_UP\_ICON);s\_down\_bitmap = gbitmap\_create\_with\_resource(RESOURCE\_ID\_DOWN\_ICON);s\_check\_bitmap = gbitmap\_create\_with\_resource(RESOURCE\_ID\_CHECK\_ICON);// Create ActionBarLayers\_action\_bar = action\_bar\_layer\_create();action\_bar\_layer\_set\_click\_config\_provider(s\_action\_bar, click\_config\_provider);// Set the iconsaction\_bar\_layer\_set\_icon(s\_action\_bar, BUTTON\_ID\_UP, s\_up\_bitmap);action\_bar\_layer\_set\_icon(s\_action\_bar, BUTTON\_ID\_DOWN, s\_down\_bitmap);action\_bar\_layer\_set\_icon(s\_action\_bar, BUTTON\_ID\_SELECT, s\_check\_bitmap);// Add to Windowaction\_bar\_layer\_add\_to\_window(s\_action\_bar, window);
```

```
// Destroy the ActionBarLayeraction\_bar\_layer\_destroy(s\_action\_bar);// Destroy the icon GBitmapsgbitmap\_destroy(s\_up\_bitmap);gbitmap\_destroy(s\_down\_bitmap);gbitmap\_destroy(s\_check\_bitmap);
```


---


---

# Port (Custom Drawing)

Source: https://developer.repebble.com/guides/alloy/port-drawing/

The `Port` content type lets you do custom drawing within a Piu application. This combines the best of both worlds: Piu's declarative layout and component system with Poco-style direct drawing.

> **Note** : All code in this guide runs on the watch in `src/embeddedjs/main.js`.

## What is Port?

Port is a Piu content type that provides a canvas for custom drawing. Unlike other Piu content types that are styled with skins, Port content uses an `onDraw` callback where you can draw shapes, text, and graphics.

## Basic Port Usage

```
class MyPortBehavior extends Behavior {onDraw(port, x, y, width, height) {// Draw a blue rectangleport.fillColor("#0066cc", 0, 0, width, height);// Draw some textconst style = new Style({ font: "18px Gothic", color: "white" });port.drawString("Hello!", style, "white", 10, 10);}}const myPort = new Port(null, {top: 0, bottom: 0, left: 0, right: 0,Behavior: MyPortBehavior});const application = new Application(null, {skin: new Skin({ fill: "white" })});application.add(myPort);
```

## Port Drawing Methods

### Filling Shapes

```
onDraw(port, x, y, width, height) {// Fill a rectangle with a colorport.fillColor("blue", 10, 10, 50, 30);// Fill with hex colorport.fillColor("#ff6600", 70, 10, 50, 30);}
```

### Drawing Text

```
onDraw(port, x, y, width, height) {const style = new Style({font: "bold 18px Gothic",color: "black"});// Draw text at positionport.drawString("Hello World", style, "black", 10, 50);// Measure text width for alignmentconst text = "Centered";const measured = style.measure(text);const textX = (width - measured.width) / 2;port.drawString(text, style, "black", textX, 80);}
```

### Drawing Images

```
onDraw(port, x, y, width, height) {const texture = new Texture(2);// Resource IDport.drawTexture(texture, "white", 10, 10, 0, 0, texture.width, texture.height);}
```

## Updating Port Content

Call `invalidate()` to trigger a redraw:

```
class AnimatedPortBehavior extends Behavior {onDisplaying(port) {this.value = 0;port.interval = 100;// Update every 100msport.start();}onTimeChanged(port) {this.value = (this.value + 5) % 100;port.invalidate();// Request redraw}onDraw(port, x, y, width, height) {// Clear backgroundport.fillColor("white", 0, 0, width, height);// Draw bar based on current valueconst barWidth = (width \* this.value) / 100;port.fillColor("green", 0, height / 2 - 10, barWidth, 20);}}
```

## Complete Example: Live Bar Chart

This example creates an animated bar chart with random data:

```
const GRAY = "gray";const BLUE = "#1932ab";const textStyle = new Style({font: "bold 18px Gothic"});class GraphBehavior extends Behavior {onDisplaying(port) {// Initialize data arrayconst barCount = Math.floor(screen.width / 16);this.values = new Array(barCount);this.values.fill(0);// Start animationport.interval = 100;port.start();}onTimeChanged(port) {// Shift data and add new random valuethis.values.shift();this.values.push(Math.floor(Math.random() \* 100));port.invalidate();}onDraw(port, x, y, width, height) {// Draw Y-axis labels and grid linesfor (let i = 100, yOffset = 0; i \>= 0; i -= 20) {const label = String(i);const labelWidth = textStyle.measure(label).width;port.drawString(label, textStyle, "black", 30 - labelWidth, yOffset);port.fillColor(GRAY, 35, yOffset + 10, width - 35, 1);yOffset += height / 5;}// Draw barslet xOffset = 35;for (let i = 0; i \< this.values.length; i++) {const value = this.values[i];const barHeight = Math.floor((value \* (height - 10)) / 100);port.fillColor(BLUE, xOffset, height - barHeight, 12, barHeight);xOffset += 14;}}}const graph = new Port(null, {top: 0, bottom: 0, left: 0, right: 0,Behavior: GraphBehavior});const application = new Application(null, {skin: new Skin({ fill: "white" })});application.add(graph);
```

## Combining Port with Piu Layout

Port works within Piu's layout system, so you can combine custom drawing with standard Piu components:

```
import {} from "piu/MC";const headerSkin = new Skin({ fill: "darkblue" });const headerStyle = new Style({font: "bold 18px Gothic",color: "white"});class ChartBehavior extends Behavior {onDisplaying(port) {this.data = [30, 50, 80, 45, 90, 60, 75];port.invalidate();}onDraw(port, x, y, width, height) {port.fillColor("white", 0, 0, width, height);const barWidth = width / this.data.length - 4;let xPos = 2;for (const value of this.data) {const barHeight = (value / 100) \* height;port.fillColor("#4CAF50", xPos, height - barHeight, barWidth, barHeight);xPos += barWidth + 4;}}}const DashboardApp = Application.template($ =\> ({skin: new Skin({ fill: "#f0f0f0" }),contents: [Column($, {top: 0, bottom: 0, left: 0, right: 0,contents: [// Header using standard Piu LabelLabel($, {top: 0, height: 40, left: 0, right: 0,skin: headerSkin,style: headerStyle,string: "Weekly Stats"}),// Custom chart using PortPort($, {top: 10, bottom: 10, left: 10, right: 10,Behavior: ChartBehavior})]})]}));export default new DashboardApp({}, {});
```

## Port vs Poco

| Feature | Port | Poco |
| --- | --- | --- |
| Integration | Works within Piu apps | Standalone rendering |
| Layout | Uses Piu's layout system | Manual positioning |
| Updates | Call `invalidate()` | Call `begin()`/`end()` |
| Use case | Custom drawing in Piu apps | Full-screen graphics |

Use Port when you want custom drawing as part of a larger Piu UI. Use Poco when you need full control over the entire screen.

## Performance Tips

1. **Minimize invalidate() calls**: Only call when data actually changes.

2. **Draw only what's needed** : The `onDraw` callback receives bounds - use them to clip your drawing.

3. **Cache expensive calculations** : Calculate positions and sizes once, not on every draw.

4. **Use appropriate intervals** : 100ms intervals are usually sufficient for charts. Use shorter intervals only when smooth animation is needed.

## Common Patterns

### Progress Bar

```
class ProgressBehavior extends Behavior {onCreate(port, data) {this.progress = data.progress || 0;}setProgress(port, value) {this.progress = Math.max(0, Math.min(100, value));port.invalidate();}onDraw(port, x, y, width, height) {// Backgroundport.fillColor("#ddd", 0, 0, width, height);// Progress fillconst fillWidth = (width \* this.progress) / 100;port.fillColor("#4CAF50", 0, 0, fillWidth, height);}}
```

### Gauge/Meter

```
class GaugeBehavior extends Behavior {onCreate(port, data) {this.value = data.value || 0;this.max = data.max || 100;}onDraw(port, x, y, width, height) {const centerX = width / 2;const centerY = height / 2;const radius = Math.min(width, height) / 2 - 10;// Background circle (using rectangles as approximation)port.fillColor("#eee", centerX - radius, centerY - radius,radius \* 2, radius \* 2);// Value indicatorconst percentage = this.value / this.max;const indicatorHeight = radius \* 2 \* percentage;port.fillColor("#2196F3",centerX - radius, centerY + radius - indicatorHeight,radius \* 2, indicatorHeight);}}
```

## Examples

The [Pebble Examples](https://github.com/Moddable-OpenSource/pebble-examples) repository includes a Port example:

- [`hellopiu-port`](https://github.com/Moddable-OpenSource/pebble-examples/tree/main/hellopiu-port) - animated bar graph using a Piu Port with custom drawing


---


---

# Poco Graphics

Source: https://developer.repebble.com/guides/alloy/poco-guide/

Poco is a low-level graphics rendering framework that gives you direct control over pixel drawing. It's ideal for custom graphics, games, and watchfaces where you need precise control over rendering.

> **Note** : All code in this guide runs on the watch in `src/embeddedjs/main.js`.

## Getting Started

Import Poco and create a renderer instance:

```
import Poco from "commodetto/Poco";const render = new Poco(screen);
```

The `screen` global provides access to the Pebble display.

## Basic Drawing

All drawing happens between `begin()` and `end()` calls:

```
render.begin();// Drawing commands hererender.end();
```

You can also specify a clip region to update only part of the screen:

```
render.begin(x, y, width, height);// Only draws within the specified rectanglerender.end();
```

## Colors

Create colors using `makeColor()` with RGB values (0-255):

```
const black = render.makeColor(0, 0, 0);const white = render.makeColor(255, 255, 255);const red = render.makeColor(255, 0, 0);const gray = render.makeColor(128, 128, 128);const lightBlue = render.makeColor(0x80, 0xc0, 0xff);
```

## Drawing Shapes

### Rectangles

```
// Filled rectanglerender.fillRectangle(color, x, y, width, height);// Example: fill the entire screen whiterender.fillRectangle(white, 0, 0, render.width, render.height);
```

### Rounded Rectangles

```
// Rounded rectangle with radius// corners is a bitmask: 0b0001=TL, 0b0010=TR, 0b0100=BL, 0b1000=BRrender.drawRoundRect(x, y, width, height, color, radius, corners);// All corners roundedrender.drawRoundRect(10, 10, 100, 50, black, 8);// Only top corners roundedrender.drawRoundRect(10, 10, 100, 50, black, 8, 0b0011);// Frame (outline) of rounded rectanglerender.frameRoundRect(x, y, width, height, color, radius);
```

### Lines

```
// Draw a line with specified thicknessrender.drawLine(x1, y1, x2, y2, color, thickness);// Example: diagonal linesrender.drawLine(0, 0, render.width, render.height, gray, 4);render.drawLine(0, render.height, render.width, 0, gray, 4);
```

### Circles

```
// Draw a circle or arc// startAngle and endAngle are in degreesrender.drawCircle(color, centerX, centerY, radius, startAngle, endAngle);// Full circlerender.drawCircle(black, 90, 90, 30, 0, 360);// Arc (quarter circle)render.drawCircle(blue, 90, 90, 30, 0, 90);
```

## Text Rendering

### Using Pebble Built-in Fonts

```
import Poco from "commodetto/Poco";const render = new Poco(screen);const font = new render.Font("Bitham-Black", 30);const black = render.makeColor(0, 0, 0);render.begin();render.drawText("Hello!", font, black, 10, 50);render.end();
```

Available Pebble fonts: - `Gothic-Regular` (various sizes) - `Gothic-Bold` - `Bitham-Black` - `Bitham-Bold` - `Roboto-Condensed` - `Leco-Regular` - `Droid-Serif`

The available sizes are limited for each font family. See the [System Fonts](https://developer.repebble.com/guides/app-resources/system-fonts.md) reference for the full table of all fonts, styles, and sizes.

### Centering Text

Use `getTextWidth()` to measure text for centering:

```
const msg = "Hello!";const width = render.getTextWidth(msg, font);const x = (render.width - width) / 2;const y = (render.height - font.height) / 2;render.drawText(msg, font, black, x, y);
```

### Using Custom Fonts (Moddable SDK Fonts)

For custom fonts bundled with your app, use `parseBMF` and `parseRLE`:

```
import Poco from "commodetto/Poco";import parseBMF from "commodetto/parseBMF";import parseRLE from "commodetto/parseRLE";const render = new Poco(screen);const black = render.makeColor(0, 0, 0);// Load custom font from resourcesfunction getFont(name, size) {const font = parseBMF(new Resource(`${name}-${size}.fnt`));font.bitmap = parseRLE(new Resource(`${name}-${size}-alpha.bm4`));return font;}const openSans = getFont("OpenSans-Regular", 21);const noto = getFont("NotoSansJP-Regular", 24);render.begin();render.drawText("Hello!", openSans, black, 10, 10);render.drawText("新宿出口", noto, black, 10, 40);// Japanese textrender.end();
```

Custom fonts allow Unicode support and unique typography not available in built-in Pebble fonts.

## Drawing Images

### Bitmaps

Load bitmaps from resources using `PebbleBitmap`:

```
import Poco from "commodetto/Poco";const render = new Poco(screen);// Load bitmap by resource IDconst bitmap = new Poco.PebbleBitmap(2);render.begin();// Center the bitmapconst x = (render.width - bitmap.width) / 2;const y = (render.height - bitmap.height) / 2;render.drawBitmap(bitmap, x, y);render.end();
```

Bitmaps have `width` and `height` properties for positioning.

### PDC (Pebble Draw Command) Images

PDC images are vector graphics converted from SVG:

```
import Poco from "commodetto/Poco";const render = new Poco(screen);// Load PDC image by resource IDconst pdc = new Poco.PebbleDrawCommandImage(2);render.begin();// Center the PDC imageconst x = (render.width - pdc.width) / 2;const y = (render.height - pdc.height) / 2;render.drawDCI(pdc, x, y);render.end();
```

### PDC Sequences (Animations)

PDC sequences are animated vector graphics. Use the `time` property to advance through frames:

```
import Poco from "commodetto/Poco";const render = new Poco(screen);const gray = render.makeColor(128, 128, 128);const dcs = new Poco.PebbleDrawCommandSequence(2);console.log("Sequence dimensions: " + dcs.width + " x " + dcs.height);console.log("Sequence duration: " + dcs.duration + " ms");function draw() {render.begin();render.fillRectangle(gray, 0, 0, render.width, render.height);render.drawDCI(dcs,(render.width - dcs.width) / 2,(render.height - dcs.height) / 2);render.end();// Advance to next frameconst frameDuration = dcs.frameDuration;dcs.time += frameDuration;setTimeout(draw, frameDuration);}draw();
```

PDC sequences have these properties:

- `width`, `height` - Dimensions of the sequence
- `duration` - Total animation duration in milliseconds
- `frameDuration` - Duration of current frame
- `time` - Current playback position (set this to advance)

## Animation

Use `setInterval()` for frame-based animations. The interval is a request - if Pebble OS can't render fast enough, the actual frame rate will be lower. Smoothest results come from requesting a frame rate that can be consistently achieved:

```
import Poco from "commodetto/Poco";const render = new Poco(screen);const white = render.makeColor(255, 255, 255);const black = render.makeColor(0, 0, 0);let x = 0;setInterval(() =\> {render.begin();// Clear screenrender.fillRectangle(white, 0, 0, render.width, render.height);// Draw moving circlerender.drawCircle(black, x, 90, 20, 0, 360);render.end();x = (x + 2) % render.width;}, 50);// ~20 fps
```

### Rotating PDC Images

PDC images can be transformed. Use `clone()` and `rotate()` for rotation:

```
import Poco from "commodetto/Poco";const render = new Poco(screen);const gray = render.makeColor(128, 128, 128);const dci = new Poco.PebbleDrawCommandImage(2);console.log("PDC dimensions: " + dci.width + " x " + dci.height);let angle = 0;setInterval(() =\> {render.begin();render.fillRectangle(gray, 0, 0, render.width, render.height);// Clone, rotate around center, then drawrender.drawDCI(dci.clone().rotate(angle, dci.width / 2, dci.height / 2),(render.width - dci.width) / 2,(render.height - dci.height) / 2);angle += Math.PI / 30;render.end();}, 50);// ~20fps
```

The `rotate()` method takes angle in radians and pivot point coordinates.

### Scaling PDC Images

PDC images can also be scaled dynamically:

```
import Poco from "commodetto/Poco";const render = new Poco(screen);const gray = render.makeColor(128, 128, 128);const dci = new Poco.PebbleDrawCommandImage(2);console.log("PDC size: " + dci.width + " x " + dci.height);const start = Date.now();setInterval(() =\> {// Animate scale with elastic easingconst progress = ((Date.now() - start) % 1500) / 1500;const scale = Math.elasticEaseOut(progress);// Center the scaled imageconst cx = (render.width - dci.width \* scale) / 2;const cy = (render.height - dci.height \* scale) / 2;render.begin();render.fillRectangle(gray, 0, 0, render.width, render.height);render.drawDCI(dci.clone().scale(scale), cx, cy);render.end();}, 50);
```

The `scale()` method takes a scale factor (1.0 = original size).

### PDC Transformation Methods

| Method | Description |
| --- | --- |
| `clone()` | Create a copy for transformation |
| `rotate(angle, pivotX, pivotY)` | Rotate by angle (radians) around pivot |
| `scale(factor)` | Scale uniformly by factor |

Always call `clone()` before transforming to preserve the original.

## Complete Example: Animated Display

```
import Poco from "commodetto/Poco";console.log("Starting animation demo");const render = new Poco(screen);const black = render.makeColor(0, 0, 0);const white = render.makeColor(255, 255, 255);const gray = render.makeColor(128, 128, 128);let angle = 0;setInterval(() =\> {render.begin(0, 0, render.width, render.height);// Backgroundrender.fillRectangle(white, 0, 0, render.width, render.height);// Diagonal linesrender.drawLine(0, 0, render.width, render.height, gray, 4);render.drawLine(0, render.height, render.width, 0, gray, 4);// Rounded rectangle frameconst margin = 30;render.drawRoundRect(margin, margin,render.width - (margin \* 2),render.height - (margin \* 2),black, 8);// Rotating arcconst cx = render.width / 2;const cy = render.height / 2;render.drawCircle(gray, cx, cy, 15, angle, angle + 270);render.end();angle = (angle + 10) % 360;}, 50);
```

## Screen Properties

The `render` object provides useful screen information:

| Property | Description |
| --- | --- |
| `render.width` | Screen width in pixels |
| `render.height` | Screen height in pixels |

## Performance Tips

1. **Minimize draw area** : Use `begin(x, y, w, h)` to only redraw changed regions
2. **Batch drawing** : Do all drawing between a single `begin()`/`end()` pair
3. **Reuse colors** : Create colors once and store them in variables
4. **Preload fonts** : Create font objects once at startup
5. **Use PDC for complex graphics** : Vector graphics scale better and use less memory than bitmaps

## Poco vs Piu

| Feature | Poco | Piu |
| --- | --- | --- |
| Approach | Procedural | Declarative |
| Control | Low-level, pixel-perfect | High-level, automatic layout |
| Best for | Games, watchfaces, custom graphics | Apps with standard UI patterns |
| Learning curve | Simpler concepts | More abstraction to learn |
| Performance | More control over optimization | Framework handles optimization |

Use Poco when you need precise control over every pixel. Use Piu when you want automatic layout and a component-based architecture.

## Examples

The [Pebble Examples](https://github.com/Moddable-OpenSource/pebble-examples) repository includes several Poco examples:

- [`hellopoco-gbitmap`](https://github.com/Moddable-OpenSource/pebble-examples/tree/main/hellopoco-gbitmap) - rendering Pebble GBitmap bitmaps
- [`hellopoco-text`](https://github.com/Moddable-OpenSource/pebble-examples/tree/main/hellopoco-text) - text rendering with Moddable SDK fonts
- [`hellopoco-pebbletext`](https://github.com/Moddable-OpenSource/pebble-examples/tree/main/hellopoco-pebbletext) - text rendering with Pebble's built-in fonts
- [`hellopoco-pebblegraphics`](https://github.com/Moddable-OpenSource/pebble-examples/tree/main/hellopoco-pebblegraphics) - lines, rounded rectangles, and circles
- [`hellopoco-pdc`](https://github.com/Moddable-OpenSource/pebble-examples/tree/main/hellopoco-pdc) - rendering PDC (Draw Command) SVG images
- [`hellopoco-pdc-rotate`](https://github.com/Moddable-OpenSource/pebble-examples/tree/main/hellopoco-pdc-rotate) - rotating a PDC image
- [`hellopoco-pdc-scale`](https://github.com/Moddable-OpenSource/pebble-examples/tree/main/hellopoco-pdc-scale) - scaling a PDC image with easing
- [`hellopoco-pdc-sequence`](https://github.com/Moddable-OpenSource/pebble-examples/tree/main/hellopoco-pdc-sequence) - animated PDC image sequences


---


---

# Animations

Source: https://developer.repebble.com/guides/alloy/animations/

Alloy provides powerful animation capabilities through the Timeline class and built-in easing functions. These work with both Piu UI components and Poco graphics.

> **Note** : All code in this guide runs on the watch in `src/embeddedjs/main.js`.

## Timeline Basics

The Timeline class creates smooth, coordinated animations:

```
import Timeline from "piu/Timeline";class AnimatedBehavior extends Behavior {onDisplaying(content) {const timeline = this.timeline = new Timeline();// Animate 'y' property from current to 100 over 750mstimeline.to(content, { y: 100 }, 750, Math.quadEaseOut, 0);// Setup playbackcontent.duration = timeline.duration;timeline.seekTo(0);content.time = 0;content.start();}onTimeChanged(content) {this.timeline.seekTo(content.time);}onFinished(content) {console.log("Animation complete!");}}
```

### Timeline Methods

| Method | Description |
| --- | --- |
| `to(target, properties, duration, easing, delay)` | Animate properties to new values |
| `from(target, properties, duration, easing, delay)` | Animate properties from values |
| `on(target, properties, duration, easing, delay)` | Keyframe animation |
| `seekTo(time)` | Jump to specific time in animation |

### Timeline Properties

| Property | Description |
| --- | --- |
| `duration` | Total duration of all animations |

## Easing Functions

Easing functions control the rate of change during animations. All easing functions are available on the `Math` object:

### Available Easing Functions

The [`hellopiu-timeline`](https://github.com/Moddable-OpenSource/pebble-examples/tree/main/hellopiu-timeline) example demonstrates most of these easing equations in action.

| Ease In | Ease Out | Description |
| --- | --- | --- |
| `Math.backEaseIn` | `Math.backEaseOut` | Overshoots then returns |
| `Math.bounceEaseIn` | `Math.bounceEaseOut` | Bouncing effect |
| `Math.circularEaseIn` | `Math.circularEaseOut` | Circular curve |
| `Math.cubicEaseIn` | `Math.cubicEaseOut` | Cubic curve (smooth) |
| `Math.elasticEaseIn` | `Math.elasticEaseOut` | Spring/elastic effect |
| `Math.exponentialEaseIn` | `Math.exponentialEaseOut` | Exponential curve |
| `Math.quadEaseIn` | `Math.quadEaseOut` | Quadratic curve |
| `Math.quartEaseIn` | `Math.quartEaseOut` | Quartic curve |
| `Math.quintEaseIn` | `Math.quintEaseOut` | Quintic curve |
| `Math.sineEaseIn` | `Math.sineEaseOut` | Sinusoidal curve |

### Using Easing Functions

```
// Linear (no easing) - define your ownfunction linearEase(fraction) {return fraction;}// Use built-in easingtimeline.to(content, { y: 200 }, 500, Math.bounceEaseOut, 0);// Ease in then ease outtimeline.to(content, { x: 100 }, 300, Math.quadEaseIn, 0);timeline.to(content, { x: 200 }, 300, Math.quadEaseOut, 300);
```

### Easing Function Characteristics

- **EaseIn** : Starts slow, ends fast
- **EaseOut** : Starts fast, ends slow
- **Bounce** : Creates a bouncing effect at the end
- **Elastic** : Creates a spring-like overshoot
- **Back** : Pulls back before moving forward

## Animating in Poco

For Poco graphics, use easing functions with `setInterval`:

```
import Poco from "commodetto/Poco";const render = new Poco(screen);const gray = render.makeColor(128, 128, 128);const blue = render.makeColor(0, 100, 255);const start = Date.now();const duration = 1500;setInterval(() =\> {// Calculate animation progress (0 to 1)const elapsed = (Date.now() - start) % duration;const progress = elapsed / duration;// Apply easing functionconst eased = Math.elasticEaseOut(progress);// Animate size based on eased valueconst size = 20 + (60 \* eased);const x = (render.width - size) / 2;const y = (render.height - size) / 2;render.begin();render.fillRectangle(gray, 0, 0, render.width, render.height);render.fillRectangle(blue, x, y, size, size);render.end();}, 50);// ~20fps
```

## Scaling PDC Images

Animate PDC image scaling with easing:

```
import Poco from "commodetto/Poco";const render = new Poco(screen);const gray = render.makeColor(128, 128, 128);const dci = new Poco.PebbleDrawCommandImage(2);console.log("PDC size: " + dci.width + " x " + dci.height);const start = Date.now();setInterval(() =\> {// Calculate scale with elastic easingconst progress = ((Date.now() - start) % 1500) / 1500;const scale = Math.elasticEaseOut(progress);// Calculate centered position for scaled imageconst cx = (render.width - dci.width \* scale) / 2;const cy = (render.height - dci.height \* scale) / 2;render.begin();render.fillRectangle(gray, 0, 0, render.width, render.height);render.drawDCI(dci.clone().scale(scale), cx, cy);render.end();}, 50);
```

## Complete Piu Animation Example

Here's a complete example showing Timeline animations with multiple easing functions:

```
import {} from "piu/MC";import Timeline from "piu/Timeline";const WHITE = "white";const BLACK = "black";const GRAY = "gray";const backgroundSkin = new Skin({ fill: BLACK });const headerSkin = new Skin({ fill: WHITE });const boxSkin = new Skin({ fill: GRAY });const borderSkin = new Skin({fill: "transparent",stroke: WHITE,borders: { left: 2, right: 2, top: 2, bottom: 2 }});const headerStyle = new Style({font: "bold 18px Gothic",color: BLACK});// List of easing functions to demonstrateconst easingFunctions = [{ name: "quadEase", out: Math.quadEaseOut, in: Math.quadEaseIn },{ name: "bounceEase", out: Math.bounceEaseOut, in: Math.bounceEaseIn },{ name: "elasticEase", out: Math.elasticEaseOut, in: Math.elasticEaseIn },{ name: "backEase", out: Math.backEaseOut, in: Math.backEaseIn },];class AnimationBehavior extends Behavior {onCreate(container) {this.index = 0;}onDisplaying(container) {this.startAnimation(container);}startAnimation(container) {const easing = easingFunctions[this.index];const box = container.first;const bottom = container.height - box.height - 4;// Animate downconst timeline = this.timeline = new Timeline();timeline.to(box, { y: bottom }, 750, easing.out, 0);timeline.to(box, { y: 4 }, 750, easing.in, 250);container.duration = timeline.duration + 500;timeline.seekTo(0);container.time = 0;container.start();}onTimeChanged(container) {this.timeline.seekTo(container.time);}onFinished(container) {// Move to next easing functionthis.index = (this.index + 1) % easingFunctions.length;this.startAnimation(container);}}const AnimationApp = Application.template($ =\> ({skin: backgroundSkin,contents: [Column($, {top: 0, bottom: 0, left: 0, right: 0,contents: [Label($, {top: 0, height: 30, left: 0, right: 0,skin: headerSkin,style: headerStyle,string: "Animation Demo"}),Container($, {top: 10, bottom: 10, left: 10, right: 10,skin: borderSkin,contents: [Content($, {top: 4, height: 25, width: 25,skin: boxSkin})],Behavior: AnimationBehavior})]})]}));export default new AnimationApp({}, {});
```

## Animation Best Practices

1. **Choose appropriate easing** : Use `quadEaseOut` for UI transitions, `bounceEaseOut` for playful effects, `elasticEaseOut` for attention-grabbing animations.

2. **Keep animations short** : 200-500ms for UI transitions, up to 1000ms for decorative animations.

3. **Use appropriate frame rates** : 30fps (33ms interval) is usually sufficient. 60fps (17ms interval) for smoother animations at higher battery cost. Note that these are requests - if Pebble OS can't keep up, the actual frame rate will be lower. Smoothest results tend to come from requesting a frame rate that can be consistently achieved.

4. **Clean up animations** : Stop intervals and timelines when no longer needed.

5. **Consider battery life** : Frequent screen updates drain battery. Use animations sparingly on watchfaces.

## Combining Animations

Chain multiple animations using Timeline delays:

```
const timeline = new Timeline();// First animation: move righttimeline.to(content, { x: 100 }, 300, Math.quadEaseOut, 0);// Second animation: move down (starts after 300ms)timeline.to(content, { y: 100 }, 300, Math.quadEaseOut, 300);// Third animation: fade (starts after 600ms)timeline.to(content, { state: 1 }, 200, Math.quadEaseOut, 600);
```

## Looping Animations

Create looping animations by restarting in `onFinished`:

```
class LoopingBehavior extends Behavior {onDisplaying(content) {this.setupAnimation(content);}setupAnimation(content) {const timeline = this.timeline = new Timeline();timeline.to(content, { y: 100 }, 500, Math.sineEaseOut, 0);timeline.to(content, { y: 0 }, 500, Math.sineEaseIn, 500);content.duration = timeline.duration;timeline.seekTo(0);content.time = 0;content.start();}onTimeChanged(content) {this.timeline.seekTo(content.time);}onFinished(content) {// Restart the animationthis.setupAnimation(content);}}
```

## Examples

The [Pebble Examples](https://github.com/Moddable-OpenSource/pebble-examples) repository includes an animation example:

- [`hellopiu-timeline`](https://github.com/Moddable-OpenSource/pebble-examples/tree/main/hellopiu-timeline) - demonstrates various easing equations with Timeline animation


---


---

# Color Picker Tool

Source: https://developer.repebble.com/guides/tools-and-resources/color-picker/

Click a hexagon in the color map to see its SDK constant and how to use it in your Pebble app.

[Uncorrected](javascript:void(0))

[Sunlight](javascript:void(0))

| Name: | |
| Sample: | |
| HTML code: | `` |
| Uncorrected HTML code: | `` |
| SDK Constant: | `` |
| Code (RGB): | `` |
| Code (Hex): | `` |

#### Example Code Segment


---


---

# ActionBarLayer

Source: https://developer.repebble.com/docs/c/User_Interface/Layers/ActionBarLayer/

Vertical, bar-shaped control widget on the right edge of the window

![](https://developer.repebble.com/assets/images/docs/c/aplite/action_bar_layer.png) ![](https://developer.repebble.com/assets/images/docs/c/aplite/action_bar_layer.png) ![](https://developer.repebble.com/assets/images/docs/c/aplite/action_bar_layer.png) ![](https://developer.repebble.com/assets/images/docs/c/aplite/action_bar_layer.png) ![](https://developer.repebble.com/assets/images/docs/c/aplite/action_bar_layer.png)

ActionBarLayer is a Layer that displays a bar on the right edge of the window. The bar can contain up to 3 icons, each corresponding with one of the buttons on the right side of the watch. The purpose of each icon is to provide a hint (feed-forward) to what action a click on the respective button will cause.

The action bar is useful when there are a few (up to 3) main actions that are desirable to be able to take quickly, literally with one press of a button.

### More actions

If there are more than 3 actions the user might want to take:

- Try assigning the top and bottom icons of the action bar to the two most immediate actions and use the middle icon to push a Window with a MenuLayer with less immediate actions.

- Secondary actions that are not vital, can be "hidden" under a long click. Try to group similar actions to one button. For example, in a Music app, a single click on the top button is tied to the action to jump to the previous track. Holding that same button means seek backwards.

### Directionality mapping

When the top and bottom buttons are used to control navigating through a (potentially virtual, non-visible) list of items, follow this guideline:

- Tie the top button to the action that goes to the _previous_ item in the list, for example "jump to previous track" in a Music app.

- Tie the bottom button to the action that goes to the _next_ item in the list, for example "jump to next track" in a Music app.

### Geometry

- The action bar's width varies per platform. 30px on most displays, 34px on Emery and Gabbro, and 40px on Chalk. Use the [ACTION\_BAR\_WIDTH](https://developer.repebble.com/docs/c/User_Interface/Layers/ActionBarLayer.md#ACTION_BAR_WIDTH) define.

- Icons should not be wider than 28 pixels, or taller than 18 pixels. It is recommended to use a size of around 15 x 15 pixels for the "visual core" of the icon, and extending or contracting where needed. 

The code example below shows how to do the initial setup of the action bar in a window's `.load` handler. Configuring the button actions is similar to the process when using [window\_set\_click\_config\_provider()](https://developer.repebble.com/docs/c/User_Interface/Window.md#window_set_click_config_provider). See [Clicks](https://developer.repebble.com/docs/c/User_Interface/Clicks.md) for more information.

```
ActionBarLayer \*action\_bar;// The implementation of my\_next\_click\_handler and my\_previous\_click\_handler// is omitted for the sake of brevity. See the Clicks reference docs.void click\_config\_provider(void \*context) {window\_single\_click\_subscribe(BUTTON\_ID\_DOWN, (ClickHandler) my\_next\_click\_handler);window\_single\_click\_subscribe(BUTTON\_ID\_UP, (ClickHandler) my\_previous\_click\_handler);}void window\_load(Window \*window) {...// Initialize the action bar:action\_bar = action\_bar\_layer\_create();// Associate the action bar with the window:action\_bar\_layer\_add\_to\_window(action\_bar, window);// Set the click config provider:action\_bar\_layer\_set\_click\_config\_provider(action\_bar,click\_config\_provider);// Set the icons:// The loading of the icons is omitted for brevity... See gbitmap\_create\_with\_resource()action\_bar\_layer\_set\_icon\_animated(action\_bar, BUTTON\_ID\_UP, my\_icon\_previous, true);action\_bar\_layer\_set\_icon\_animated(action\_bar, BUTTON\_ID\_DOWN, my\_icon\_next, true);}
```

## Function Documentation

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

ActionBarLayer \* action\_bar\_layer\_create(void)

Creates a new ActionBarLayer on the heap and initalizes it with the default values.

- Background color: [GColorBlack](https://developer.repebble.com/docs/c/Graphics/Graphics_Types/Color_Definitions.md#GColorBlack)

- No click configuration provider (`NULL`)

- No icons

- Not added to / associated with any window, thus not catching any button input yet. 

#### Returns

A pointer to the ActionBarLayer. `NULL` if the ActionBarLayer could not be created

ActionBarLayer \* action\_bar\_layer\_create(void)

Creates a new ActionBarLayer on the heap and initalizes it with the default values.

- Background color: [GColorBlack](https://developer.repebble.com/docs/c/Graphics/Graphics_Types/Color_Definitions.md#GColorBlack)

- No click configuration provider (`NULL`)

- No icons

- Not added to / associated with any window, thus not catching any button input yet. 

#### Returns

A pointer to the ActionBarLayer. `NULL` if the ActionBarLayer could not be created

ActionBarLayer \* action\_bar\_layer\_create(void)

Creates a new ActionBarLayer on the heap and initializes it with the default values.

- Background color: [GColorBlack](https://developer.repebble.com/docs/c/Graphics/Graphics_Types/Color_Definitions.md#GColorBlack)

- No click configuration provider (`NULL`)

- No icons

- Not added to / associated with any window, thus not catching any button input yet. 

#### Returns

A pointer to the ActionBarLayer. `NULL` if the ActionBarLayer could not be created

void action\_bar\_layer\_destroy(ActionBarLayer \* action\_bar\_layer)

Destroys a ActionBarLayer previously created by action\_bar\_layer\_create.

Layer \* action\_bar\_layer\_get\_layer(ActionBarLayer \* action\_bar\_layer)

Gets the "root" Layer of the action bar layer, which is the parent for the sub- layers used for its implementation.

#### Parameters
 action\_bar\_layer

Pointer to the ActionBarLayer for which to get the "root" Layer

#### Returns

The "root" Layer of the action bar layer.

void action\_bar\_layer\_set\_context(ActionBarLayer \* action\_bar, void \* context)

Sets the context parameter, which will be passed in to [ClickHandler](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ClickHandler) callbacks and the [ClickConfigProvider](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ClickConfigProvider) callback of the action bar.

##### Note

By default, a pointer to the action bar itself is passed in, if the context has not been set or if it has been set to `NULL`.

#### Parameters
 action\_bar

The action bar for which to assign the new context

 context

The new context

#### See Also
[action\_bar\_layer\_set\_click\_config\_provider()](https://developer.repebble.com/docs/c/User_Interface/Layers/ActionBarLayer.md#action_bar_layer_set_click_config_provider)  
[Clicks](https://developer.repebble.com/docs/c/User_Interface/Clicks.md)

void action\_bar\_layer\_set\_click\_config\_provider(ActionBarLayer \* action\_bar, [ClickConfigProvider](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ClickConfigProvider) click\_config\_provider)

Sets the click configuration provider callback of the action bar. In this callback your application can associate handlers to the different types of click events for each of the buttons, see [Clicks](https://developer.repebble.com/docs/c/User_Interface/Clicks.md).

##### Notes

If the action bar had already been added to a window and the window is currently on-screen, the click configuration provider will be called before this function returns. Otherwise, it will be called by the system when the window becomes on-screen.

The `.raw` handlers cannot be used without breaking the automatic highlighting of the segment of the action bar that for which a button is

#### Parameters
 action\_bar

The action bar for which to assign a new click configuration provider

 click\_config\_provider

The new click configuration provider

#### See Also
[action\_bar\_layer\_set\_icon()](https://developer.repebble.com/docs/c/User_Interface/Layers/ActionBarLayer.md#action_bar_layer_set_icon)

void action\_bar\_layer\_set\_icon(ActionBarLayer \* action\_bar, [ButtonId](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ButtonId) button\_id, const GBitmap \* icon)

Sets an action bar icon onto one of the 3 slots as identified by `button_id`. Only BUTTON\_ID\_UP, BUTTON\_ID\_SELECT and BUTTON\_ID\_DOWN can be used. The transition will not be animated. Whenever an icon is set, the click configuration provider will be called, to give the application the opportunity to reconfigure the button interaction.

#### Parameters
 action\_bar

The action bar for which to set the new icon

 button\_id

The identifier of the button for which to set the icon

 icon

Pointer to the GBitmap icon

#### See Also
[action\_bar\_layer\_set\_icon\_animated()](https://developer.repebble.com/docs/c/User_Interface/Layers/ActionBarLayer.md#action_bar_layer_set_icon_animated)  
[action\_bar\_layer\_set\_icon\_press\_animation()](https://developer.repebble.com/docs/c/User_Interface/Layers/ActionBarLayer.md#action_bar_layer_set_icon_press_animation)  
[action\_bar\_layer\_set\_click\_config\_provider()](https://developer.repebble.com/docs/c/User_Interface/Layers/ActionBarLayer.md#action_bar_layer_set_click_config_provider)

void action\_bar\_layer\_clear\_icon(ActionBarLayer \* action\_bar, [ButtonId](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ButtonId) button\_id)

Convenience function to clear out an existing icon. All it does is call `action_bar_layer_set_icon(action_bar, button_id, NULL)`

#### Parameters
 action\_bar

The action bar for which to clear an icon

 button\_id

The identifier of the button for which to clear the icon

#### See Also
[action\_bar\_layer\_set\_icon()](https://developer.repebble.com/docs/c/User_Interface/Layers/ActionBarLayer.md#action_bar_layer_set_icon)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

void action\_bar\_layer\_add\_to\_window(ActionBarLayer \* action\_bar, struct Window \* window)

Adds the action bar's layer on top of the window's root layer. It also adjusts the layout of the action bar to match the geometry of the window it gets added to. Lastly, it calls [window\_set\_click\_config\_provider\_with\_context()](https://developer.repebble.com/docs/c/User_Interface/Window.md#window_set_click_config_provider_with_context) on the window to set it up to work with the internal callback and raw click handlers of the action bar, to enable the highlighting of the section of the action bar when the user presses a button.

##### Notes

After this call, do not use [window\_set\_click\_config\_provider\_with\_context()](https://developer.repebble.com/docs/c/User_Interface/Window.md#window_set_click_config_provider_with_context) with the window that the action bar has been added to (this would de-associate the action bar's click config provider and context). Instead use [action\_bar\_layer\_set\_click\_config\_provider()](https://developer.repebble.com/docs/c/User_Interface/Layers/ActionBarLayer.md#action_bar_layer_set_click_config_provider) and [action\_bar\_layer\_set\_context()](https://developer.repebble.com/docs/c/User_Interface/Layers/ActionBarLayer.md#action_bar_layer_set_context) to register the click configuration provider to configure the buttons actions.

It is advised to call this is in the window's `.load` or `.appear` handler. Make sure to call [action\_bar\_layer\_remove\_from\_window()](https://developer.repebble.com/docs/c/User_Interface/Layers/ActionBarLayer.md#action_bar_layer_remove_from_window) in the window's `.unload` or `.disappear` handler.

Adding additional layers to the window's root layer after this calll can occlude the action bar.

#### Parameters
 action\_bar

The action bar to associate with the window

 window

The window with which the action bar is to be associated

void action\_bar\_layer\_add\_to\_window(ActionBarLayer \* action\_bar, struct Window \* window)

Adds the action bar's layer on top of the window's root layer. It also adjusts the layout of the action bar to match the geometry of the window it gets added to. Lastly, it calls [window\_set\_click\_config\_provider\_with\_context()](https://developer.repebble.com/docs/c/User_Interface/Window.md#window_set_click_config_provider_with_context) on the window to set it up to work with the internal callback and raw click handlers of the action bar, to enable the highlighting of the section of the action bar when the user presses a button.

##### Notes

After this call, do not use [window\_set\_click\_config\_provider\_with\_context()](https://developer.repebble.com/docs/c/User_Interface/Window.md#window_set_click_config_provider_with_context) with the window that the action bar has been added to (this would de-associate the action bar's click config provider and context). Instead use [action\_bar\_layer\_set\_click\_config\_provider()](https://developer.repebble.com/docs/c/User_Interface/Layers/ActionBarLayer.md#action_bar_layer_set_click_config_provider) and [action\_bar\_layer\_set\_context()](https://developer.repebble.com/docs/c/User_Interface/Layers/ActionBarLayer.md#action_bar_layer_set_context) to register the click configuration provider to configure the buttons actions.

It is advised to call this is in the window's `.load` or `.appear` handler. Make sure to call [action\_bar\_layer\_remove\_from\_window()](https://developer.repebble.com/docs/c/User_Interface/Layers/ActionBarLayer.md#action_bar_layer_remove_from_window) in the window's `.unload` or `.disappear` handler.

Adding additional layers to the window's root layer after this calll can occlude the action bar.

#### Parameters
 action\_bar

The action bar to associate with the window

 window

The window with which the action bar is to be associated

void action\_bar\_layer\_add\_to\_window(ActionBarLayer \* action\_bar, struct Window \* window)

Adds the action bar's layer on top of the window's root layer. It also adjusts the layout of the action bar to match the geometry of the window it gets added to. Lastly, it calls [window\_set\_click\_config\_provider\_with\_context()](https://developer.repebble.com/docs/c/User_Interface/Window.md#window_set_click_config_provider_with_context) on the window to set it up to work with the internal callback and raw click handlers of the action bar, to enable the highlighting of the section of the action bar when the user presses a button.

##### Notes

After this call, do not use [window\_set\_click\_config\_provider\_with\_context()](https://developer.repebble.com/docs/c/User_Interface/Window.md#window_set_click_config_provider_with_context) with the window that the action bar has been added to (this would de-associate the action bar's click config provider and context). Instead use [action\_bar\_layer\_set\_click\_config\_provider()](https://developer.repebble.com/docs/c/User_Interface/Layers/ActionBarLayer.md#action_bar_layer_set_click_config_provider) and [action\_bar\_layer\_set\_context()](https://developer.repebble.com/docs/c/User_Interface/Layers/ActionBarLayer.md#action_bar_layer_set_context) to register the click configuration provider to configure the buttons actions.

It is advised to call this is in the window's `.load` or `.appear` handler. Make sure to call [action\_bar\_layer\_remove\_from\_window()](https://developer.repebble.com/docs/c/User_Interface/Layers/ActionBarLayer.md#action_bar_layer_remove_from_window) in the window's `.unload` or `.disappear` handler.

Adding additional layers to the window's root layer after this call can occlude the action bar.

#### Parameters
 action\_bar

The action bar to associate with the window

 window

The window with which the action bar is to be associated

void action\_bar\_layer\_remove\_from\_window(ActionBarLayer \* action\_bar)

Removes the action bar from the window and unconfigures the window's click configuration provider. `NULL` is set as the window's new click config provider and also as its callback context. If it has not been added to a window before, this function is a no-op.

#### Parameters
 action\_bar

The action bar to de-associate from its current window

void action\_bar\_layer\_set\_background\_color(ActionBarLayer \* action\_bar, GColor background\_color)

Sets the background color of the action bar. Defaults to [GColorBlack](https://developer.repebble.com/docs/c/Graphics/Graphics_Types/Color_Definitions.md#GColorBlack). The action bar's layer is automatically marked dirty.

#### Parameters
 action\_bar

The action bar of which to set the background color

 background\_color

The new background color

void action\_bar\_layer\_set\_icon\_animated(ActionBarLayer \* action\_bar, [ButtonId](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ButtonId) button\_id, const GBitmap \* icon, bool animated)

Sets an action bar icon onto one of the 3 slots as identified by `button_id`. Only BUTTON\_ID\_UP, BUTTON\_ID\_SELECT and BUTTON\_ID\_DOWN can be used. Optionally, if `animated` is `true`, the transition will be animated. Whenever an icon is set, the click configuration provider will be called, to give the application the opportunity to reconfigure the button interaction.

#### Parameters
 action\_bar

The action bar for which to set the new icon

 button\_id

The identifier of the button for which to set the icon

 icon

Pointer to the GBitmap icon

 animated

True = animate the transition, False = do not animate the transition

#### See Also
[action\_bar\_layer\_set\_icon()](https://developer.repebble.com/docs/c/User_Interface/Layers/ActionBarLayer.md#action_bar_layer_set_icon)  
[action\_bar\_layer\_set\_icon\_press\_animation()](https://developer.repebble.com/docs/c/User_Interface/Layers/ActionBarLayer.md#action_bar_layer_set_icon_press_animation)  
[action\_bar\_layer\_set\_click\_config\_provider()](https://developer.repebble.com/docs/c/User_Interface/Layers/ActionBarLayer.md#action_bar_layer_set_click_config_provider)

void action\_bar\_layer\_set\_icon\_press\_animation(ActionBarLayer \* action\_bar, [ButtonId](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ButtonId) button\_id, ActionBarLayerIconPressAnimation animation)

Sets the animation to use while a button is pressed on an ActionBarLayer. By default we use ActionBarLayerIconPressAnimationMoveLeft.

#### Parameters
 action\_bar

The action bar for which to set the press animation

 button\_id

The button for which to set the press animation

 animation

The animation to use.

#### See Also
[action\_bar\_layer\_set\_icon\_animated()](https://developer.repebble.com/docs/c/User_Interface/Layers/ActionBarLayer.md#action_bar_layer_set_icon_animated)  
[action\_bar\_layer\_set\_click\_config\_provider()](https://developer.repebble.com/docs/c/User_Interface/Layers/ActionBarLayer.md#action_bar_layer_set_click_config_provider)

## Enum Documentation

enum ActionBarLayerIconPressAnimation

#### Enumerators
ActionBarLayerIconPressAnimationNoneActionBarLayerIconPressAnimationMoveLeftActionBarLayerIconPressAnimationMoveUpActionBarLayerIconPressAnimationMoveRightActionBarLayerIconPressAnimationMoveDown

## Typedef Documentation

 typedef struct ActionBarLayer ActionBarLayer

## Macro Definition Documentation

#define ACTION\_BAR\_WIDTH [\_ACTION\_BAR\_WIDTH](https://developer.repebble.com/docs/c/User_Interface/Layers/ActionBarLayer.md#_ACTION_BAR_WIDTH)(PBL\_PLATFORM\_TYPE\_CURRENT)

The width of the action bar in pixels.

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define \_ACTION\_BAR\_WIDTH ( plat)

The width of the action bar in pixels, for all platforms.

#define \_ACTION\_BAR\_WIDTH ( plat)

The width of the action bar in pixels, for all platforms.

#define \_ACTION\_BAR\_WIDTH ( plat)

The width of the action bar in pixels, for all platforms.

#define NUM\_ACTION\_BAR\_ITEMS 3

The maximum number of action bar items.


---


---

# ActionMenu

Source: https://developer.repebble.com/docs/c/User_Interface/Window/ActionMenu/

## Function Documentation

char \* action\_menu\_item\_get\_label(const ActionMenuItem \* item)

Getter for the label of a given ActionMenuItem.

#### Parameters
 item

the ActionMenuItem of interest

#### Returns

a pointer to the string label. NULL if invalid.

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

void \* action\_menu\_item\_get\_action\_data(const ActionMenuItem \* item)

Getter for the action\_data pointer of a given ActionMenuitem.

#### Parameters
 item

the ActionMenuItem of interest

#### Returns

a pointer to the data. NULL if invalid.

#### See Also
[action\_menu\_level\_add\_action](https://developer.repebble.com/docs/c/User_Interface/Window/ActionMenu.md#action_menu_level_add_action)

void \* action\_menu\_item\_get\_action\_data(const ActionMenuItem \* item)

Getter for the action\_data pointer of a given ActionMenuitem.

#### Parameters
 item

the ActionMenuItem of interest

#### Returns

a pointer to the data. NULL if invalid.

#### See Also
[action\_menu\_level\_add\_action](https://developer.repebble.com/docs/c/User_Interface/Window/ActionMenu.md#action_menu_level_add_action)

void \* action\_menu\_item\_get\_action\_data(const ActionMenuItem \* item)

Getter for the action\_data pointer of a given ActionMenuItem.

#### Parameters
 item

the ActionMenuItem of interest

#### Returns

a pointer to the data. NULL if invalid.

#### See Also
[action\_menu\_level\_add\_action](https://developer.repebble.com/docs/c/User_Interface/Window/ActionMenu.md#action_menu_level_add_action)

ActionMenuLevel \* action\_menu\_level\_create([uint16\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint16_t) max\_items)

Create a new action menu level with storage allocated for a given number of items.

##### Notes

levels are freed alongside the whole hierarchy so no destroy API is provided.

by default, levels are using ActionMenuLevelDisplayModeWide. Use [action\_menu\_level\_set\_display\_mode](https://developer.repebble.com/docs/c/User_Interface/Window/ActionMenu.md#action_menu_level_set_display_mode) to change it.

#### Parameters
 max\_items

the max number of items that will be displayed at that level

#### See Also
[action\_menu\_hierarchy\_destroy](https://developer.repebble.com/docs/c/User_Interface/Window/ActionMenu.md#action_menu_hierarchy_destroy)

void action\_menu\_level\_set\_display\_mode(ActionMenuLevel \* level, [ActionMenuLevelDisplayMode](https://developer.repebble.com/docs/c/User_Interface/Window/ActionMenu.md#ActionMenuLevelDisplayMode) display\_mode)

Set the action menu display mode.

#### Parameters
 level

The ActionMenuLevel whose display mode you want to change

 display\_mode

The display mode for the action menu (3 vs. 1 item per row)

ActionMenuItem \* action\_menu\_level\_add\_action(ActionMenuLevel \* level, const char \* label, [ActionMenuPerformActionCb](https://developer.repebble.com/docs/c/User_Interface/Window/ActionMenu.md#ActionMenuPerformActionCb) cb, void \* action\_data)

Add an action to an ActionLevel.

#### Parameters
 level

the level to add the action to

 label

the text to display for the action in the menu

 cb

the callback that will be triggered when this action is actuated

 action\_data

data to pass to the callback for this action

#### Returns

a reference to the new ActionMenuItem on success, NULL if the level is full

ActionMenuItem \* action\_menu\_level\_add\_child(ActionMenuLevel \* level, ActionMenuLevel \* child, const char \* label)

Add a child to this ActionMenuLevel.

#### Parameters
 level

the parent level

 child

the child level

 label

the text to display in the action menu for this level

#### Returns

a reference to the new ActionMenuItem on success, NULL if the level is full

void action\_menu\_hierarchy\_destroy(const ActionMenuLevel \* root, [ActionMenuEachItemCb](https://developer.repebble.com/docs/c/User_Interface/Window/ActionMenu.md#ActionMenuEachItemCb) each\_cb, void \* context)

Destroy a hierarchy of ActionMenuLevels.

##### Notes

Typical implementations will cleanup memory allocated for the item label/data associated with each item in the callback

Hierarchy is traversed in post-order. In other words, all children items are freed before their parent is freed.

#### Parameters
 root

the root level in the hierarchy

 each\_cb

a callback to call on every ActionMenuItem in every level

 context

a context pointer to pass to each\_cb on invocation

void \* action\_menu\_get\_context(ActionMenu \* action\_menu)

Get the context pointer this ActionMenu was created with.

#### Parameters
 action\_menu

A pointer to an ActionMenu

#### Returns

the context pointer initially provided in the [ActionMenuConfig](https://developer.repebble.com/docs/c/User_Interface/Window/ActionMenu.md#ActionMenuConfig). NULL if none exists.

ActionMenuLevel \* action\_menu\_get\_root\_level(ActionMenu \* action\_menu)

Get the root level of an ActionMenu.

#### Parameters
 action\_menu

the ActionMenu you want to know about

#### Returns

a pointer to the root ActionMenuLevel for the given ActionMenu, NULL if invalid

ActionMenu \* action\_menu\_open([ActionMenuConfig](https://developer.repebble.com/docs/c/User_Interface/Window/ActionMenu.md#ActionMenuConfig) \* config)

Open a new ActionMenu. The ActionMenu acts much like a window. It fills the whole screen and handles clicks.

#### Parameters
 config

the configuration info for this new ActionMenu

#### Returns

the new ActionMenu

void action\_menu\_freeze(ActionMenu \* action\_menu)

Freeze the ActionMenu. The ActionMenu will no longer respond to user input.

##### Note

this API should be used when waiting for asynchronous operation.

#### Parameters
 action\_menu

the ActionMenu

void action\_menu\_unfreeze(ActionMenu \* action\_menu)

Unfreeze the ActionMenu previously frozen with [action\_menu\_freeze](https://developer.repebble.com/docs/c/User_Interface/Window/ActionMenu.md#action_menu_freeze).

#### Parameters
 action\_menu

the ActionMenu to unfreeze

void action\_menu\_set\_result\_window(ActionMenu \* action\_menu, Window \* result\_window)

Set the result window for an ActionMenu. The result window will be shown when the ActionMenu closes.

##### Note

repeated call will result in only the last call to be applied, i.e. only one result window is ever set

#### Parameters
 action\_menu

the ActionMenu

 result\_window

the window to insert, pass NULL to remove the current result window

void action\_menu\_close(ActionMenu \* action\_menu, bool animated)

Close the ActionMenu, whether it is frozen or not.

##### Note

this API can be used on a frozen ActionMenu once the data required to build the result window has been received and the result window has been set

#### Parameters
 action\_menu

the ActionMenu to close

 animated

whether or not show a close animation

## Data Structure Documentation

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

struct ActionMenuConfig

Configuration struct for the ActionMenu.

#### Data Fields
const ActionMenuLevel \* root\_level

the root level of the ActionMenu

void \* context

a context pointer which will be accessbile when actions are performed

struct [ActionMenuConfig](https://developer.repebble.com/docs/c/User_Interface/Window/ActionMenu.md#ActionMenuConfig) colors[ActionMenuDidCloseCb](https://developer.repebble.com/docs/c/User_Interface/Window/ActionMenu.md#ActionMenuDidCloseCb) will\_close

Called immediately before the ActionMenu closes.

[ActionMenuDidCloseCb](https://developer.repebble.com/docs/c/User_Interface/Window/ActionMenu.md#ActionMenuDidCloseCb) did\_close

a callback used to cleanup memory after the menu has closed

ActionMenuAlign align

struct ActionMenuConfig

Configuration struct for the ActionMenu.

#### Data Fields
const ActionMenuLevel \* root\_level

the root level of the ActionMenu

void \* context

a context pointer which will be accessbile when actions are performed

struct [ActionMenuConfig](https://developer.repebble.com/docs/c/User_Interface/Window/ActionMenu.md#ActionMenuConfig) colors[ActionMenuDidCloseCb](https://developer.repebble.com/docs/c/User_Interface/Window/ActionMenu.md#ActionMenuDidCloseCb) will\_close

Called immediately before the ActionMenu closes.

[ActionMenuDidCloseCb](https://developer.repebble.com/docs/c/User_Interface/Window/ActionMenu.md#ActionMenuDidCloseCb) did\_close

a callback used to cleanup memory after the menu has closed

ActionMenuAlign align

struct ActionMenuConfig

Configuration struct for the ActionMenu.

#### Data Fields
const ActionMenuLevel \* root\_level

the root level of the ActionMenu

void \* context

a context pointer which will be accessible when actions are performed

struct [ActionMenuConfig](https://developer.repebble.com/docs/c/User_Interface/Window/ActionMenu.md#ActionMenuConfig) colors[ActionMenuDidCloseCb](https://developer.repebble.com/docs/c/User_Interface/Window/ActionMenu.md#ActionMenuDidCloseCb) will\_close

Called immediately before the ActionMenu closes.

[ActionMenuDidCloseCb](https://developer.repebble.com/docs/c/User_Interface/Window/ActionMenu.md#ActionMenuDidCloseCb) did\_close

a callback used to cleanup memory after the menu has closed

ActionMenuAlign align

## Enum Documentation

enum ActionMenuAlign

#### Enumerators
ActionMenuAlignTopActionMenuAlignCenter

enum ActionMenuLevelDisplayMode

enum value that controls whether menu items are displayed in a grid (similarly to the emoji replies) or in a single column (reminiscent of [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md))

#### Enumerators
ActionMenuLevelDisplayModeWide

Each item gets its own row.

ActionMenuLevelDisplayModeThin

Grid view: multiple items per row.

## Typedef Documentation

 typedef struct ActionMenuItem ActionMenuItem

 typedef struct ActionMenuLevel ActionMenuLevel

 typedef struct ActionMenu ActionMenu

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

 typedef void(\* ActionMenuDidCloseCb)(ActionMenu \*menu, const ActionMenuItem \*performed\_action, void \*context) 

Callback executed after the ActionMenu has closed, so memory may be freed.

#### Parameters
 root\_level

the root level passed to the ActionMenu

 performed\_action

the ActionMenuItem for the action that was performed, NULL if the ActionMenu is closing without an action being selected by the user

 context

the context passed to the ActionMenu

 typedef void(\* ActionMenuDidCloseCb)(ActionMenu \*menu, const ActionMenuItem \*performed\_action, void \*context) 

Callback executed after the ActionMenu has closed, so memory may be freed.

#### Parameters
 root\_level

the root level passed to the ActionMenu

 performed\_action

the ActionMenuItem for the action that was performed, NULL if the ActionMenu is closing without an action being selected by the user

 context

the context passed to the ActionMenu

 typedef void(\* ActionMenuDidCloseCb)(ActionMenu \*menu, const ActionMenuItem \*performed\_action, void \*context) 

Callback executed after the ActionMenu has closed, so memory may be freed.

#### Parameters
 menu

the ActionMenu

 performed\_action

the ActionMenuItem for the action that was performed, NULL if the ActionMenu is closing without an action being selected by the user

 context

the context passed to the ActionMenu

 typedef void(\* ActionMenuPerformActionCb)(ActionMenu \*action\_menu, const ActionMenuItem \*action, void \*context) 

Callback executed when a given action is selected.

##### Note

the action menu is closed immediately after an action is performed, unless it is frozen in the [ActionMenuPerformActionCb](https://developer.repebble.com/docs/c/User_Interface/Window/ActionMenu.md#ActionMenuPerformActionCb)

#### Parameters
 action\_menu

the action menu currently on screen

 action

the action that was triggered

 context

the context passed to the action menu

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

 typedef void(\* ActionMenuEachItemCb)(const ActionMenuItem \*item, void \*context) 

Callback invoked for each item in an action menu hierarchy.

#### Parameters
 item

the current action menu item

 a

caller-provided context callback

 typedef void(\* ActionMenuEachItemCb)(const ActionMenuItem \*item, void \*context) 

Callback invoked for each item in an action menu hierarchy.

#### Parameters
 item

the current action menu item

 a

caller-provided context callback

 typedef void(\* ActionMenuEachItemCb)(const ActionMenuItem \*item, void \*context) 

Callback invoked for each item in an action menu hierarchy.

#### Parameters
 item

the current action menu item

 context

a caller-provided callback context


---


---

# Animation

Source: https://developer.repebble.com/docs/c/User_Interface/Animation/

Abstract framework to create arbitrary animations

The Animation framework provides your Pebble app with an base layer to create arbitrary animations. The simplest way to work with animations is to use the layer frame [PropertyAnimation](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md), which enables you to move a Layer around on the screen. Using [animation\_set\_implementation()](https://developer.repebble.com/docs/c/User_Interface/Animation.md#animation_set_implementation), you can implement a custom animation.

Refer to the

[User Interface Layers chapter in the Pebble Developer Guides](https://developer.repebble.com/guides/user-interfaces/layers.md)
 (chapter "Animation") for a conceptual overview of the animation framework and on how to write custom animations. 
## Modules

#### [PropertyAnimation](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md)

A PropertyAnimation animates the value of a "property" of a "subject" over time.

## Function Documentation

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

Animation \* animation\_create(void)

Creates a new Animation on the heap and initalizes it with the default values.

- Duration: 250ms,

- Curve: AnimationCurveEaseInOut (ease-in-out),

- Delay: 0ms,

- Handlers: `{NULL, NULL}` (none),

- Context: `NULL` (none),

- Implementation: `NULL` (no implementation),

- Scheduled: no 

#### Returns

A pointer to the animation. `NULL` if the animation could not be created

Animation \* animation\_create(void)

Creates a new Animation on the heap and initalizes it with the default values.

- Duration: 250ms,

- Curve: AnimationCurveEaseInOut (ease-in-out),

- Delay: 0ms,

- Handlers: `{NULL, NULL}` (none),

- Context: `NULL` (none),

- Implementation: `NULL` (no implementation),

- Scheduled: no 

#### Returns

A pointer to the animation. `NULL` if the animation could not be created

Animation \* animation\_create(void)

Creates a new Animation on the heap and initializes it with the default values.

- Duration: 250ms,

- Curve: AnimationCurveEaseInOut (ease-in-out),

- Delay: 0ms,

- Handlers: `{NULL, NULL}` (none),

- Context: `NULL` (none),

- Implementation: `NULL` (no implementation),

- Scheduled: no 

#### Returns

A pointer to the animation. `NULL` if the animation could not be created

bool animation\_destroy(Animation \* animation)

Destroys an Animation previously created by animation\_create.

#### Returns

true if successful, false on failure

Animation \* animation\_clone(Animation \* from)

Animation \* animation\_sequence\_create(Animation \* animation\_a, Animation \* animation\_b, Animation \* animation\_c, ...)

Create a new sequence animation from a list of 2 or more other animations. The returned animation owns the animations that were provided as arguments and no further write operations on those handles are allowed. The variable length argument list must be terminated with a NULL ptr.

##### Note

the maximum number of animations that can be supplied to this method is 20

#### Parameters
 animation\_a

the first required component animation

 animation\_b

the second required component animation

 animation\_c

either the third component, or NULL if only adding 2 components

#### Returns

The newly created sequence animation

Animation \* animation\_sequence\_create\_from\_array(Animation \*\* animation\_array, [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) array\_len)

An alternate form of [animation\_sequence\_create()](https://developer.repebble.com/docs/c/User_Interface/Animation.md#animation_sequence_create) that accepts an array of other animations.

##### Note

the maximum number of elements allowed in animation\_array is 256

#### Parameters
 animation\_array

an array of component animations to include

 array\_len

the number of elements in the animation\_array

#### Returns

The newly created sequence animation

Animation \* animation\_spawn\_create(Animation \* animation\_a, Animation \* animation\_b, Animation \* animation\_c, ...)

Create a new spawn animation from a list of 2 or more other animations. The returned animation owns the animations that were provided as arguments and no further write operations on those handles are allowed. The variable length argument list must be terminated with a NULL ptr.

##### Note

the maximum number of animations that can be supplied to this method is 20

#### Parameters
 animation\_a

the first required component animation

 animation\_b

the second required component animation

 animation\_c

either the third component, or NULL if only adding 2 components

#### Returns

The newly created spawn animation or NULL on failure

Animation \* animation\_spawn\_create\_from\_array(Animation \*\* animation\_array, [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) array\_len)

An alternate form of [animation\_spawn\_create()](https://developer.repebble.com/docs/c/User_Interface/Animation.md#animation_spawn_create) that accepts an array of other animations.

##### Note

the maximum number of elements allowed in animation\_array is 256

#### Parameters
 animation\_array

an array of component animations to include

 array\_len

the number of elements in the animation\_array

#### Returns

The newly created spawn animation or NULL on failure

bool animation\_set\_elapsed(Animation \* animation, [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) elapsed\_ms)

Seek to a specific location in the animation. Only forward seeking is allowed. Returns true if successful, false if the passed in seek location is invalid.

#### Parameters
 animation

the animation for which to set the elapsed.

 elapsed\_ms

the new elapsed time in milliseconds

#### Returns

true if successful, false if the requested elapsed is invalid.

bool animation\_get\_elapsed(Animation \* animation, int32\_t \* elapsed\_ms)

Get the current location in the animation.

##### Note

The animation must be scheduled to get the elapsed time. If it is not schedule, this method will return false.

#### Parameters
 animation

The animation for which to fetch the elapsed.

 elapsed\_ms (out)

pointer to variable that will contain the elapsed time in milliseconds

#### Returns

true if successful, false on failure

bool animation\_set\_reverse(Animation \* animation, bool reverse)

Set an animation to run in reverse (or forward)

##### Note

Trying to set an attribute when an animation is immutable will return false (failure). An animation is immutable once it has been added to a sequence or spawn animation or has been scheduled.

#### Parameters
 animation

the animation to operate on

 reverse

set to true to run in reverse, false to run forward

#### Returns

true if successful, false on failure

bool animation\_get\_reverse(Animation \* animation)

Get the reverse setting of an animation.

#### Parameters
 animation

The animation for which to get the setting

#### Returns

the reverse setting

bool animation\_set\_play\_count(Animation \* animation, [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) play\_count)

Set an animation to play N times. The default is 1.

##### Note

Trying to set an attribute when an animation is immutable will return false (failure). An animation is immutable once it has been added to a sequence or spawn animation or has been scheduled.

#### Parameters
 animation

the animation to set the play count of

 play\_count

number of times to play this animation. Set to ANIMATION\_PLAY\_COUNT\_INFINITE to make an animation repeat indefinitely.

#### Returns

true if successful, false on failure

[uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) animation\_get\_play\_count(Animation \* animation)

Get the play count of an animation.

#### Parameters
 animation

The animation for which to get the setting

#### Returns

the play count

bool animation\_set\_duration(Animation \* animation, [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) duration\_ms)

Sets the time in milliseconds that an animation takes from start to finish.

##### Note

Trying to set an attribute when an animation is immutable will return false (failure). An animation is immutable once it has been added to a sequence or spawn animation or has been scheduled.

#### Parameters
 animation

The animation for which to set the duration.

 duration\_ms

The duration in milliseconds of the animation. This excludes any optional delay as set using [animation\_set\_delay()](https://developer.repebble.com/docs/c/User_Interface/Animation.md#animation_set_delay).

#### Returns

true if successful, false on failure

[uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) animation\_get\_duration(Animation \* animation, bool include\_delay, bool include\_play\_count)

Get the static duration of an animation from start to end (ignoring how much has already played, if any).

#### Parameters
 animation

The animation for which to get the duration

 include\_delay

if true, include the delay time

 include\_play\_count

if true, incorporate the play\_count

#### Returns

the duration, in milliseconds. This includes any optional delay a set using [animation\_set\_delay](https://developer.repebble.com/docs/c/User_Interface/Animation.md#animation_set_delay).

bool animation\_set\_delay(Animation \* animation, [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) delay\_ms)

Sets an optional delay for the animation.

##### Note

Trying to set an attribute when an animation is immutable will return false (failure). An animation is immutable once it has been added to a sequence or spawn animation or has been scheduled.

#### Parameters
 animation

The animation for which to set the delay.

 delay\_ms

The delay in milliseconds that the animation system should wait from the moment the animation is scheduled to starting the animation.

#### Returns

true if successful, false on failure

[uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) animation\_get\_delay(Animation \* animation)

Get the delay of an animation in milliseconds.

#### Parameters
 animation

The animation for which to get the setting

#### Returns

the delay in milliseconds

bool animation\_set\_curve(Animation \* animation, [AnimationCurve](https://developer.repebble.com/docs/c/User_Interface/Animation.md#AnimationCurve) curve)

Sets the animation curve for the animation.

##### Note

Trying to set an attribute when an animation is immutable will return false (failure). An animation is immutable once it has been added to a sequence or spawn animation or has been scheduled.

#### Parameters
 animation

The animation for which to set the curve.

 curve

The type of curve.

#### Returns

true if successful, false on failure

#### See Also
[AnimationCurve](https://developer.repebble.com/docs/c/User_Interface/Animation.md#AnimationCurve)

[AnimationCurve](https://developer.repebble.com/docs/c/User_Interface/Animation.md#AnimationCurve) animation\_get\_curve(Animation \* animation)

Gets the animation curve for the animation.

#### Parameters
 animation

The animation for which to get the curve.

#### Returns

The type of curve.

bool animation\_set\_custom\_curve(Animation \* animation, [AnimationCurveFunction](https://developer.repebble.com/docs/c/User_Interface/Animation.md#AnimationCurveFunction) curve\_function)

Sets a custom animation curve function.

##### Note

Trying to set an attribute when an animation is immutable will return false (failure). An animation is immutable once it has been added to a sequence or spawn animation or has been scheduled.

#### Parameters
 animation

The animation for which to set the curve.

 curve\_function

The custom animation curve function.

#### Returns

true if successful, false on failure

#### See Also
[AnimationCurveFunction](https://developer.repebble.com/docs/c/User_Interface/Animation.md#AnimationCurveFunction)

[AnimationCurveFunction](https://developer.repebble.com/docs/c/User_Interface/Animation.md#AnimationCurveFunction) animation\_get\_custom\_curve(Animation \* animation)

Gets the custom animation curve function for the animation.

#### Parameters
 animation

The animation for which to get the curve.

#### Returns

The custom animation curve function for the given animation. NULL if not set.

bool animation\_set\_handlers(Animation \* animation, [AnimationHandlers](https://developer.repebble.com/docs/c/User_Interface/Animation.md#AnimationHandlers) callbacks, void \* context)

Sets the callbacks for the animation. Often an application needs to run code at the start or at the end of an animation. Using this function is possible to register callback functions with an animation, that will get called at the start and end of the animation.

##### Note

Trying to set an attribute when an animation is immutable will return false (failure). An animation is immutable once it has been added to a sequence or spawn animation or has been scheduled.

#### Parameters
 animation

The animation for which to set up the callbacks.

 callbacks

The callbacks.

 context

A pointer to application specific data, that will be passed as an argument by the animation subsystem when a callback is called.

#### Returns

true if successful, false on failure

void \* animation\_get\_context(Animation \* animation)

Gets the application-specific callback context of the animation. This `void` pointer is passed as an argument when the animation system calls [AnimationHandlers](https://developer.repebble.com/docs/c/User_Interface/Animation.md#AnimationHandlers) callbacks. The context pointer can be set to point to any application specific data using [animation\_set\_handlers()](https://developer.repebble.com/docs/c/User_Interface/Animation.md#animation_set_handlers).

#### Parameters
 animation

The animation.

#### See Also
[animation\_set\_handlers](https://developer.repebble.com/docs/c/User_Interface/Animation.md#animation_set_handlers)

bool animation\_schedule(Animation \* animation)

Schedules the animation. Call this once after configuring an animation to get it to start running.

If the animation's implementation has a `.setup` callback it will get called before this function returns.

##### Note

If the animation was already scheduled, it will first unschedule it and then re-schedule it again. Note that in that case, the animation's `.stopped` handler, the implementation's `.teardown` and `.setup` will get called, due to the unscheduling and scheduling.

#### Parameters
 animation

The animation to schedule.

#### Returns

true if successful, false on failure

#### See Also
[animation\_unschedule()](https://developer.repebble.com/docs/c/User_Interface/Animation.md#animation_unschedule)

bool animation\_unschedule(Animation \* animation)

Unschedules the animation, which in effect stops the animation.

##### Notes

If the animation was not yet finished, unscheduling it will cause its `.stopped` handler to get called, with the "finished" argument set to false.

If the animation is not scheduled or NULL, calling this routine is effectively a no-op

#### Parameters
 animation

The animation to unschedule.

#### Returns

true if successful, false on failure

#### See Also
[animation\_schedule()](https://developer.repebble.com/docs/c/User_Interface/Animation.md#animation_schedule)

void animation\_unschedule\_all(void)

Unschedules all animations of the application.

#### See Also
[animation\_unschedule](https://developer.repebble.com/docs/c/User_Interface/Animation.md#animation_unschedule)

bool animation\_is\_scheduled(Animation \* animation)

##### Note

An animation will be scheduled when it is running and not finished yet. An animation that has finished is automatically unscheduled. For convenience, passing in a NULL animation argument will simply return false

#### Parameters
 animation

The animation for which to get its scheduled state.

#### Returns

True if the animation was scheduled, or false if it was not.

#### See Also
[animation\_schedule](https://developer.repebble.com/docs/c/User_Interface/Animation.md#animation_schedule)  
[animation\_unschedule](https://developer.repebble.com/docs/c/User_Interface/Animation.md#animation_unschedule)

bool animation\_set\_implementation(Animation \* animation, const [AnimationImplementation](https://developer.repebble.com/docs/c/User_Interface/Animation.md#AnimationImplementation) \* implementation)

Sets the implementation of the custom animation. When implementing custom animations, use this function to specify what functions need to be called to for the setup, frame update and teardown of the animation.

##### Note

Trying to set an attribute when an animation is immutable will return false (failure). An animation is immutable once it has been added to a sequence or spawn animation or has been scheduled.

#### Parameters
 animation

The animation for which to set the implementation.

 implementation

The structure with function pointers to the implementation of the setup, update and teardown functions.

#### Returns

true if successful, false on failure

#### See Also
[AnimationImplementation](https://developer.repebble.com/docs/c/User_Interface/Animation.md#AnimationImplementation)

const [AnimationImplementation](https://developer.repebble.com/docs/c/User_Interface/Animation.md#AnimationImplementation) \* animation\_get\_implementation(Animation \* animation)

Gets the implementation of the custom animation.

#### Parameters
 animation

The animation for which to get the implementation.

#### Returns

NULL if animation implementation has not been setup.

#### See Also
[AnimationImplementation](https://developer.repebble.com/docs/c/User_Interface/Animation.md#AnimationImplementation)

## Data Structure Documentation

struct AnimationHandlers

The handlers that will get called when an animation starts and stops. See documentation with the function pointer types for more information.

#### Data Fields
[AnimationStartedHandler](https://developer.repebble.com/docs/c/User_Interface/Animation.md#AnimationStartedHandler) started

The handler that will be called when an animation is started.

[AnimationStoppedHandler](https://developer.repebble.com/docs/c/User_Interface/Animation.md#AnimationStoppedHandler) stopped

The handler that will be called when an animation is stopped.

#### See Also
[animation\_set\_handlers](https://developer.repebble.com/docs/c/User_Interface/Animation.md#animation_set_handlers)

struct AnimationImplementation

The 3 callbacks that implement a custom animation. Only the `.update` callback is mandatory, `.setup` and `.teardown` are optional. See the documentation with the function pointer typedefs for more information.

The diagram below illustrates the order in which callbacks can be expected to get called over the life cycle of an animation. It also illustrates where the implementation of different animation callbacks are intended to be “living”. ![](https://developer.repebble.com/assets/images/docs/c/aplite/animations.png) ![](https://developer.repebble.com/assets/images/docs/c/aplite/animations.png) ![](https://developer.repebble.com/assets/images/docs/c/aplite/animations.png) ![](https://developer.repebble.com/assets/images/docs/c/aplite/animations.png) ![](https://developer.repebble.com/assets/images/docs/c/aplite/animations.png)

##### Note

The `.setup` callback is called immediately after scheduling the animation, regardless if there is a delay set for that animation using [animation\_set\_delay()](https://developer.repebble.com/docs/c/User_Interface/Animation.md#animation_set_delay).

#### Data Fields
[AnimationSetupImplementation](https://developer.repebble.com/docs/c/User_Interface/Animation.md#AnimationSetupImplementation) setup

Called by the animation system when an animation is scheduled, to prepare it for running. This callback is optional and can be left `NULL` when not needed.

[AnimationUpdateImplementation](https://developer.repebble.com/docs/c/User_Interface/Animation.md#AnimationUpdateImplementation) update

Called by the animation system when the animation needs to calculate the next animation frame. This callback is mandatory and should not be left `NULL`.

[AnimationTeardownImplementation](https://developer.repebble.com/docs/c/User_Interface/Animation.md#AnimationTeardownImplementation) teardown

Called by the animation system when an animation is unscheduled, to clean up after it has run. This callback is optional and can be left `NULL` when not needed.

#### See Also
[AnimationSetupImplementation](https://developer.repebble.com/docs/c/User_Interface/Animation.md#AnimationSetupImplementation)  
[AnimationUpdateImplementation](https://developer.repebble.com/docs/c/User_Interface/Animation.md#AnimationUpdateImplementation)  
[AnimationTeardownImplementation](https://developer.repebble.com/docs/c/User_Interface/Animation.md#AnimationTeardownImplementation)

## Enum Documentation

enum AnimationCurve

Values that are used to indicate the different animation curves, which determine the speed at which the animated value(s) change(s).

#### Enumerators
AnimationCurveLinear

Linear curve: the velocity is constant.

AnimationCurveEaseIn

Bicubic ease-in: accelerate from zero velocity.

AnimationCurveEaseOut

Bicubic ease-in: decelerate to zero velocity.

AnimationCurveEaseInOut

Bicubic ease-in-out: accelerate from zero velocity, decelerate to zero velocity.

AnimationCurveDefaultAnimationCurveCustomFunction

Custom (user-provided) animation curve.

AnimationCurveCustomInterpolationFunction

User-provided interpolation function.

AnimationCurve\_Reserved1AnimationCurve\_Reserved2

## Typedef Documentation

 typedef struct Animation Animation

 typedef int32\_t AnimationProgress

The type used to represent how far an animation has progressed. This is passed to the animation's update handler.

 typedef [AnimationProgress](https://developer.repebble.com/docs/c/User_Interface/Animation.md#AnimationProgress)(\* AnimationCurveFunction)(AnimationProgress linear\_distance) 

The function pointer type of a custom animation curve.

#### Parameters
 linear\_distance

The linear normalized animation distance to be curved.

#### See Also
[animation\_set\_custom\_curve](https://developer.repebble.com/docs/c/User_Interface/Animation.md#animation_set_custom_curve)

 typedef void(\* AnimationStartedHandler)(Animation \*animation, void \*context) 

The function pointer type of the handler that will be called when an animation is started, just before updating the first frame of the animation.

##### Note

This is called after any optional delay as set by [animation\_set\_delay()](https://developer.repebble.com/docs/c/User_Interface/Animation.md#animation_set_delay) has expired.

#### Parameters
 animation

The animation that was started.

 context

The pointer to custom, application specific data, as set using [animation\_set\_handlers()](https://developer.repebble.com/docs/c/User_Interface/Animation.md#animation_set_handlers)

#### See Also
[animation\_set\_handlers](https://developer.repebble.com/docs/c/User_Interface/Animation.md#animation_set_handlers)

 typedef void(\* AnimationStoppedHandler)(Animation \*animation, bool finished, void \*context) 

The function pointer type of the handler that will be called when the animation is stopped.

##### Note

This animation (i.e.: the `animation` parameter) may be destroyed here. It is not recommended to unschedule or destroy a **different** Animation within this Animation's `stopped` handler.

#### Parameters
 animation

The animation that was stopped.

 finished

True if the animation was stopped because it was finished normally, or False if the animation was stopped prematurely, because it was unscheduled before finishing.

 context

The pointer to custom, application specific data, as set using [animation\_set\_handlers()](https://developer.repebble.com/docs/c/User_Interface/Animation.md#animation_set_handlers)

#### See Also
[animation\_set\_handlers](https://developer.repebble.com/docs/c/User_Interface/Animation.md#animation_set_handlers)

 typedef void(\* AnimationSetupImplementation)(Animation \*animation) 

Pointer to function that (optionally) prepares the animation for running. This callback is called when the animation is added to the scheduler.

#### Parameters
 animation

The animation that needs to be set up.

#### See Also
[animation\_schedule](https://developer.repebble.com/docs/c/User_Interface/Animation.md#animation_schedule)  
[AnimationTeardownImplementation](https://developer.repebble.com/docs/c/User_Interface/Animation.md#AnimationTeardownImplementation)

 typedef void(\* AnimationUpdateImplementation)(Animation \*animation, const AnimationProgress progress) 

Pointer to function that updates the animation according to the given normalized progress. This callback will be called repeatedly by the animation scheduler whenever the animation needs to be updated.

#### Parameters
 animation

The animation that needs to update; gets passed in by the animation framework.

 progress

The current normalized progress; gets passed in by the animation framework for each animation frame. The value [ANIMATION\_NORMALIZED\_MIN](https://developer.repebble.com/docs/c/User_Interface/Animation.md#ANIMATION_NORMALIZED_MIN) represents the start and [ANIMATION\_NORMALIZED\_MAX](https://developer.repebble.com/docs/c/User_Interface/Animation.md#ANIMATION_NORMALIZED_MAX) represents the end. Values outside this range (generated by a custom curve function) can be used to implement features like a bounce back effect, where the progress exceeds the desired final value before returning to complete the animation. When using a system provided curve function, each frame during the animation will have a progress value between [ANIMATION\_NORMALIZED\_MIN](https://developer.repebble.com/docs/c/User_Interface/Animation.md#ANIMATION_NORMALIZED_MIN) and [ANIMATION\_NORMALIZED\_MAX](https://developer.repebble.com/docs/c/User_Interface/Animation.md#ANIMATION_NORMALIZED_MAX) based on the animation duration and the [AnimationCurve](https://developer.repebble.com/docs/c/User_Interface/Animation.md#AnimationCurve). For example, say an animation was scheduled at t = 1.0s, has a delay of 1.0s, a duration of 2.0s and a curve of AnimationCurveLinear. Then the .update callback will get called on t = 2.0s with distance\_normalized = [ANIMATION\_NORMALIZED\_MIN](https://developer.repebble.com/docs/c/User_Interface/Animation.md#ANIMATION_NORMALIZED_MIN). For each frame thereafter until t = 4.0s, the update callback will get called where distance\_normalized is ([ANIMATION\_NORMALIZED\_MIN](https://developer.repebble.com/docs/c/User_Interface/Animation.md#ANIMATION_NORMALIZED_MIN)

- ((([ANIMATION\_NORMALIZED\_MAX](https://developer.repebble.com/docs/c/User_Interface/Animation.md#ANIMATION_NORMALIZED_MAX) - [ANIMATION\_NORMALIZED\_MIN](https://developer.repebble.com/docs/c/User_Interface/Animation.md#ANIMATION_NORMALIZED_MIN)) \* t) / duration)). Other system animation curve functions will result in a non-linear relation between distance\_normalized and time. 

 typedef void(\* AnimationTeardownImplementation)(Animation \*animation) 

Pointer to function that (optionally) cleans up the animation. This callback is called when the animation is removed from the scheduler. In case the `.setup` implementation allocated any memory, this is a good place to release that memory again.

#### Parameters
 animation

The animation that needs to be teared down.

#### See Also
[animation\_unschedule](https://developer.repebble.com/docs/c/User_Interface/Animation.md#animation_unschedule)  
[AnimationSetupImplementation](https://developer.repebble.com/docs/c/User_Interface/Animation.md#AnimationSetupImplementation)

## Macro Definition Documentation

#define ANIMATION\_DURATION\_INFINITE UINT32\_MAX

Constant to indicate "infinite" duration. This can be used with [animation\_set\_duration()](https://developer.repebble.com/docs/c/User_Interface/Animation.md#animation_set_duration) to indicate that the animation should run indefinitely. This is useful when implementing for example a frame-by-frame simulation that does not have a clear ending (e.g. a game).

##### Notes

Note that `distance_normalized` parameter that is passed into the `.update` implementation is meaningless in when an infinite duration is used.

This can be returned by animation\_get\_duration (if the play count is infinite)

#define ANIMATION\_PLAY\_COUNT\_INFINITE UINT32\_MAX

Constant to indicate infinite play count. Can be passed to [animation\_set\_play\_count()](https://developer.repebble.com/docs/c/User_Interface/Animation.md#animation_set_play_count) to repeat indefinitely.

##### Note

This can be returned by [animation\_get\_play\_count()](https://developer.repebble.com/docs/c/User_Interface/Animation.md#animation_get_play_count).

#define ANIMATION\_NORMALIZED\_MIN 0

The normalized distance at the start of the animation.

#define ANIMATION\_NORMALIZED\_MAX 65535

The normalized distance at the end of the animation.


---


---

# BitmapLayer

Source: https://developer.repebble.com/docs/c/User_Interface/Layers/BitmapLayer/

Layer that displays a bitmap image.

![](https://developer.repebble.com/assets/images/docs/c/aplite/bitmap_layer.png) ![](https://developer.repebble.com/assets/images/docs/c/aplite/bitmap_layer.png) ![](https://developer.repebble.com/assets/images/docs/c/aplite/bitmap_layer.png) ![](https://developer.repebble.com/assets/images/docs/c/aplite/bitmap_layer.png) ![](https://developer.repebble.com/assets/images/docs/c/aplite/bitmap_layer.png)

BitmapLayer is a Layer subtype that draws a GBitmap within its frame. It uses an alignment property to specify how to position the bitmap image within its frame. Optionally, when the background color is not GColorClear, it draws a solid background color behind the bitmap image, filling areas of the frame that are not covered by the bitmap image. Lastly, using the compositing mode property of the BitmapLayer, determines the way the bitmap image is drawn on top of what is underneath it (either the background color, or the layers beneath it).

### Inside the Implementation

The implementation of BitmapLayer is fairly straightforward and relies heavily on the functionality as exposed by the core drawing functions (see [Drawing Primitives](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md)). [BitmapLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/BitmapLayer.md)'s drawing callback uses [graphics\_draw\_bitmap\_in\_rect()](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md#graphics_draw_bitmap_in_rect) to perform the actual drawing of the GBitmap. It uses [grect\_align()](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#grect_align) to perform the layout of the image and it uses [graphics\_fill\_rect()](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md#graphics_fill_rect) to draw the background plane.

## Function Documentation

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

BitmapLayer \* bitmap\_layer\_create([GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) frame)

Creates a new bitmap layer on the heap and initalizes it the default values.

- Bitmap: `NULL` (none)

- Background color: GColorClear

- Compositing mode: GCompOpAssign

- Clips: `true`

#### Returns

A pointer to the BitmapLayer. `NULL` if the BitmapLayer could not be created

BitmapLayer \* bitmap\_layer\_create([GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) frame)

Creates a new bitmap layer on the heap and initalizes it the default values.

- Bitmap: `NULL` (none)

- Background color: GColorClear

- Compositing mode: GCompOpAssign

- Clips: `true`

#### Returns

A pointer to the BitmapLayer. `NULL` if the BitmapLayer could not be created

BitmapLayer \* bitmap\_layer\_create([GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) frame)

Creates a new bitmap layer on the heap and initializes it the default values.

- Bitmap: `NULL` (none)

- Background color: GColorClear

- Compositing mode: GCompOpAssign

- Clips: `true`

#### Returns

A pointer to the BitmapLayer. `NULL` if the BitmapLayer could not be created

void bitmap\_layer\_destroy(BitmapLayer \* bitmap\_layer)

Destroys a window previously created by bitmap\_layer\_create.

Layer \* bitmap\_layer\_get\_layer(const BitmapLayer \* bitmap\_layer)

Gets the "root" Layer of the bitmap layer, which is the parent for the sub- layers used for its implementation.

#### Parameters
 bitmap\_layer

Pointer to the BitmapLayer for which to get the "root" Layer

#### Returns

The "root" Layer of the bitmap layer.

const GBitmap \* bitmap\_layer\_get\_bitmap(BitmapLayer \* bitmap\_layer)

Gets the pointer to the bitmap image that the BitmapLayer is using.

#### Parameters
 bitmap\_layer

The BitmapLayer for which to get the bitmap image

#### Returns

A pointer to the bitmap image that the BitmapLayer is using

void bitmap\_layer\_set\_bitmap(BitmapLayer \* bitmap\_layer, const GBitmap \* bitmap)

Sets the bitmap onto the BitmapLayer. The bitmap is set by reference (no deep copy), thus the caller of this function has to make sure the bitmap is kept in memory.

The bitmap layer is automatically marked dirty after this operation.

#### Parameters
 bitmap\_layer

The BitmapLayer for which to set the bitmap image

 bitmap

The new GBitmap to set onto the BitmapLayer

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

void bitmap\_layer\_set\_alignment(BitmapLayer \* bitmap\_layer, [GAlign](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GAlign) alignment)

Sets the alignment of the image to draw with in frame of the BitmapLayer. The aligment parameter specifies which edges of the bitmap should overlap with the frame of the BitmapLayer. If the bitmap is smaller than the frame of the BitmapLayer, the background is filled with the background color.

The bitmap layer is automatically marked dirty after this operation.

#### Parameters
 bitmap\_layer

The BitmapLayer for which to set the aligment

 alignment

The new alignment for the image inside the BitmapLayer

void bitmap\_layer\_set\_alignment(BitmapLayer \* bitmap\_layer, [GAlign](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GAlign) alignment)

Sets the alignment of the image to draw with in frame of the BitmapLayer. The aligment parameter specifies which edges of the bitmap should overlap with the frame of the BitmapLayer. If the bitmap is smaller than the frame of the BitmapLayer, the background is filled with the background color.

The bitmap layer is automatically marked dirty after this operation.

#### Parameters
 bitmap\_layer

The BitmapLayer for which to set the aligment

 alignment

The new alignment for the image inside the BitmapLayer

void bitmap\_layer\_set\_alignment(BitmapLayer \* bitmap\_layer, [GAlign](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GAlign) alignment)

Sets the alignment of the image to draw with in frame of the BitmapLayer. The alignment parameter specifies which edges of the bitmap should overlap with the frame of the BitmapLayer. If the bitmap is smaller than the frame of the BitmapLayer, the background is filled with the background color.

The bitmap layer is automatically marked dirty after this operation.

#### Parameters
 bitmap\_layer

The BitmapLayer for which to set the alignment

 alignment

The new alignment for the image inside the BitmapLayer

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

void bitmap\_layer\_set\_background\_color(BitmapLayer \* bitmap\_layer, GColor color)

Sets the background color of bounding box that will be drawn behind the image of the BitmapLayer.

The bitmap layer is automatically marked dirty after this operation.

#### Parameters
 bitmap\_layer

The BitmapLayer for which to set the background color

 color

The new GColor to set the background to

void bitmap\_layer\_set\_background\_color(BitmapLayer \* bitmap\_layer, GColor color)

Sets the background color of bounding box that will be drawn behind the image of the BitmapLayer.

The bitmap layer is automatically marked dirty after this operation.

#### Parameters
 bitmap\_layer

The BitmapLayer for which to set the background color

 color

The new GColor to set the background to

void bitmap\_layer\_set\_background\_color(BitmapLayer \* bitmap\_layer, GColor color)

Sets the background color of bounding box that will be drawn behind the image of the BitmapLayer.

The bitmap layer is automatically marked dirty after this operation.

#### Parameters
 bitmap\_layer

The BitmapLayer for which to set the background color

 color

The new GColor to set the background to

#### See Also
[bitmap\_layer\_set\_compositing\_mode](https://developer.repebble.com/docs/c/User_Interface/Layers/BitmapLayer.md#bitmap_layer_set_compositing_mode)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

void bitmap\_layer\_set\_compositing\_mode(BitmapLayer \* bitmap\_layer, [GCompOp](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GCompOp) mode)

Sets the compositing mode of how the bitmap image is composited onto the BitmapLayer's background plane, or how it is composited onto what has been drawn beneath the BitmapLayer.

The compositing mode only affects the drawing of the bitmap and not the drawing of the background color.

For Aplite, there is no notion of "transparency" in the graphics system. However, the effect of transparency can be created by masking and using compositing modes.

For Basalt, when drawing GBitmap images, GCompOpSet will be required to apply any transparency.

The bitmap layer is automatically marked dirty after this operation.

#### Parameters
 bitmap\_layer

The BitmapLayer for which to set the compositing mode

 mode

The compositing mode to set

#### See Also
[GCompOp](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GCompOp)

void bitmap\_layer\_set\_compositing\_mode(BitmapLayer \* bitmap\_layer, [GCompOp](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GCompOp) mode)

Sets the compositing mode of how the bitmap image is composited onto the BitmapLayer's background plane, or how it is composited onto what has been drawn beneath the BitmapLayer.

The compositing mode only affects the drawing of the bitmap and not the drawing of the background color.

For Aplite, there is no notion of "transparency" in the graphics system. However, the effect of transparency can be created by masking and using compositing modes.

For Basalt, when drawing GBitmap images, GCompOpSet will be required to apply any transparency.

The bitmap layer is automatically marked dirty after this operation.

#### Parameters
 bitmap\_layer

The BitmapLayer for which to set the compositing mode

 mode

The compositing mode to set

#### See Also
[GCompOp](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GCompOp)

void bitmap\_layer\_set\_compositing\_mode(BitmapLayer \* bitmap\_layer, [GCompOp](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GCompOp) mode)

Sets the compositing mode of how the bitmap image is composited onto the BitmapLayer's background plane, or how it is composited onto what has been drawn beneath the BitmapLayer.

The compositing mode only affects the drawing of the bitmap and not the drawing of the background color.

For black&white platforms, there is no notion of "transparency" in the graphics system. However, the effect of transparency can be created by masking and using compositing modes.

For color platforms, when drawing GBitmap images, GCompOpSet is required to apply any transparency.

The bitmap layer is automatically marked dirty after this operation.

#### Parameters
 bitmap\_layer

The BitmapLayer for which to set the compositing mode

 mode

The compositing mode to set

#### See Also
[GCompOp](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GCompOp)

## Typedef Documentation

 typedef struct BitmapLayer BitmapLayer


---


---

# Color Definitions

Source: https://developer.repebble.com/docs/c/Graphics/Graphics_Types/Color_Definitions/

A list of all of the named colors available with links to the color map on the Pebble Developer website.

## Macro Definition Documentation

#define GColorBlackARGB8 ((uint8\_t)0b11000000)

#define GColorOxfordBlueARGB8 ((uint8\_t)0b11000001)

#define GColorDukeBlueARGB8 ((uint8\_t)0b11000010)

#define GColorBlueARGB8 ((uint8\_t)0b11000011)

#define GColorDarkGreenARGB8 ((uint8\_t)0b11000100)

#define GColorMidnightGreenARGB8 ((uint8\_t)0b11000101)

#define GColorCobaltBlueARGB8 ((uint8\_t)0b11000110)

#define GColorBlueMoonARGB8 ((uint8\_t)0b11000111)

#define GColorIslamicGreenARGB8 ((uint8\_t)0b11001000)

#define GColorJaegerGreenARGB8 ((uint8\_t)0b11001001)

#define GColorTiffanyBlueARGB8 ((uint8\_t)0b11001010)

#define GColorVividCeruleanARGB8 ((uint8\_t)0b11001011)

#define GColorGreenARGB8 ((uint8\_t)0b11001100)

#define GColorMalachiteARGB8 ((uint8\_t)0b11001101)

#define GColorMediumSpringGreenARGB8 ((uint8\_t)0b11001110)

#define GColorCyanARGB8 ((uint8\_t)0b11001111)

#define GColorBulgarianRoseARGB8 ((uint8\_t)0b11010000)

#define GColorImperialPurpleARGB8 ((uint8\_t)0b11010001)

#define GColorIndigoARGB8 ((uint8\_t)0b11010010)

#define GColorElectricUltramarineARGB8 ((uint8\_t)0b11010011)

#define GColorArmyGreenARGB8 ((uint8\_t)0b11010100)

#define GColorDarkGrayARGB8 ((uint8\_t)0b11010101)

#define GColorLibertyARGB8 ((uint8\_t)0b11010110)

#define GColorVeryLightBlueARGB8 ((uint8\_t)0b11010111)

#define GColorKellyGreenARGB8 ((uint8\_t)0b11011000)

#define GColorMayGreenARGB8 ((uint8\_t)0b11011001)

#define GColorCadetBlueARGB8 ((uint8\_t)0b11011010)

#define GColorPictonBlueARGB8 ((uint8\_t)0b11011011)

#define GColorBrightGreenARGB8 ((uint8\_t)0b11011100)

#define GColorScreaminGreenARGB8 ((uint8\_t)0b11011101)

#define GColorMediumAquamarineARGB8 ((uint8\_t)0b11011110)

#define GColorElectricBlueARGB8 ((uint8\_t)0b11011111)

#define GColorDarkCandyAppleRedARGB8 ((uint8\_t)0b11100000)

#define GColorJazzberryJamARGB8 ((uint8\_t)0b11100001)

#define GColorPurpleARGB8 ((uint8\_t)0b11100010)

#define GColorVividVioletARGB8 ((uint8\_t)0b11100011)

#define GColorWindsorTanARGB8 ((uint8\_t)0b11100100)

#define GColorRoseValeARGB8 ((uint8\_t)0b11100101)

#define GColorPurpureusARGB8 ((uint8\_t)0b11100110)

#define GColorLavenderIndigoARGB8 ((uint8\_t)0b11100111)

#define GColorLimerickARGB8 ((uint8\_t)0b11101000)

#define GColorBrassARGB8 ((uint8\_t)0b11101001)

#define GColorLightGrayARGB8 ((uint8\_t)0b11101010)

#define GColorBabyBlueEyesARGB8 ((uint8\_t)0b11101011)

#define GColorSpringBudARGB8 ((uint8\_t)0b11101100)

#define GColorInchwormARGB8 ((uint8\_t)0b11101101)

#define GColorMintGreenARGB8 ((uint8\_t)0b11101110)

#define GColorCelesteARGB8 ((uint8\_t)0b11101111)

#define GColorRedARGB8 ((uint8\_t)0b11110000)

#define GColorFollyARGB8 ((uint8\_t)0b11110001)

#define GColorFashionMagentaARGB8 ((uint8\_t)0b11110010)

#define GColorMagentaARGB8 ((uint8\_t)0b11110011)

#define GColorOrangeARGB8 ((uint8\_t)0b11110100)

#define GColorSunsetOrangeARGB8 ((uint8\_t)0b11110101)

#define GColorBrilliantRoseARGB8 ((uint8\_t)0b11110110)

#define GColorShockingPinkARGB8 ((uint8\_t)0b11110111)

#define GColorChromeYellowARGB8 ((uint8\_t)0b11111000)

#define GColorRajahARGB8 ((uint8\_t)0b11111001)

#define GColorMelonARGB8 ((uint8\_t)0b11111010)

#define GColorRichBrilliantLavenderARGB8 ((uint8\_t)0b11111011)

#define GColorYellowARGB8 ((uint8\_t)0b11111100)

#define GColorIcterineARGB8 ((uint8\_t)0b11111101)

#define GColorPastelYellowARGB8 ((uint8\_t)0b11111110)

#define GColorWhiteARGB8 ((uint8\_t)0b11111111)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorBlack (GColor8){.argb=GColorBlackARGB8}

[GColorBlack](https://developer.repebble.com/tools/color-picker/#000000)

#define GColorBlack (GColor8){.argb=GColorBlackARGB8}

[GColorBlack](https://developer.repebble.com/tools/color-picker/#000000)

#define GColorBlack (GColor8) { \ .argb = GColorBlackARGB8 \ }

[GColorBlack](https://developer.repebble.com/tools/color-picker/#000000)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorOxfordBlue (GColor8){.argb=GColorOxfordBlueARGB8}

[GColorOxfordBlue](https://developer.repebble.com/tools/color-picker/#000055)

#define GColorOxfordBlue (GColor8){.argb=GColorOxfordBlueARGB8}

[GColorOxfordBlue](https://developer.repebble.com/tools/color-picker/#000055)

#define GColorOxfordBlue (GColor8) { \ .argb = GColorOxfordBlueARGB8 \ }

[GColorOxfordBlue](https://developer.repebble.com/tools/color-picker/#000055)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorDukeBlue (GColor8){.argb=GColorDukeBlueARGB8}

[GColorDukeBlue](https://developer.repebble.com/tools/color-picker/#0000AA)

#define GColorDukeBlue (GColor8){.argb=GColorDukeBlueARGB8}

[GColorDukeBlue](https://developer.repebble.com/tools/color-picker/#0000AA)

#define GColorDukeBlue (GColor8) { \ .argb = GColorDukeBlueARGB8 \ }

[GColorDukeBlue](https://developer.repebble.com/tools/color-picker/#0000AA)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorBlue (GColor8){.argb=GColorBlueARGB8}

[GColorBlue](https://developer.repebble.com/tools/color-picker/#0000FF)

#define GColorBlue (GColor8){.argb=GColorBlueARGB8}

[GColorBlue](https://developer.repebble.com/tools/color-picker/#0000FF)

#define GColorBlue (GColor8) { \ .argb = GColorBlueARGB8 \ }

[GColorBlue](https://developer.repebble.com/tools/color-picker/#0000FF)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorDarkGreen (GColor8){.argb=GColorDarkGreenARGB8}

[GColorDarkGreen](https://developer.repebble.com/tools/color-picker/#005500)

#define GColorDarkGreen (GColor8){.argb=GColorDarkGreenARGB8}

[GColorDarkGreen](https://developer.repebble.com/tools/color-picker/#005500)

#define GColorDarkGreen (GColor8) { \ .argb = GColorDarkGreenARGB8 \ }

[GColorDarkGreen](https://developer.repebble.com/tools/color-picker/#005500)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorMidnightGreen (GColor8){.argb=GColorMidnightGreenARGB8}

[GColorMidnightGreen](https://developer.repebble.com/tools/color-picker/#005555)

#define GColorMidnightGreen (GColor8){.argb=GColorMidnightGreenARGB8}

[GColorMidnightGreen](https://developer.repebble.com/tools/color-picker/#005555)

#define GColorMidnightGreen (GColor8) { \ .argb = GColorMidnightGreenARGB8 \ }

[GColorMidnightGreen](https://developer.repebble.com/tools/color-picker/#005555)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorCobaltBlue (GColor8){.argb=GColorCobaltBlueARGB8}

[GColorCobaltBlue](https://developer.repebble.com/tools/color-picker/#0055AA)

#define GColorCobaltBlue (GColor8){.argb=GColorCobaltBlueARGB8}

[GColorCobaltBlue](https://developer.repebble.com/tools/color-picker/#0055AA)

#define GColorCobaltBlue (GColor8) { \ .argb = GColorCobaltBlueARGB8 \ }

[GColorCobaltBlue](https://developer.repebble.com/tools/color-picker/#0055AA)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorBlueMoon (GColor8){.argb=GColorBlueMoonARGB8}

[GColorBlueMoon](https://developer.repebble.com/tools/color-picker/#0055FF)

#define GColorBlueMoon (GColor8){.argb=GColorBlueMoonARGB8}

[GColorBlueMoon](https://developer.repebble.com/tools/color-picker/#0055FF)

#define GColorBlueMoon (GColor8) { \ .argb = GColorBlueMoonARGB8 \ }

[GColorBlueMoon](https://developer.repebble.com/tools/color-picker/#0055FF)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorIslamicGreen (GColor8){.argb=GColorIslamicGreenARGB8}

[GColorIslamicGreen](https://developer.repebble.com/tools/color-picker/#00AA00)

#define GColorIslamicGreen (GColor8){.argb=GColorIslamicGreenARGB8}

[GColorIslamicGreen](https://developer.repebble.com/tools/color-picker/#00AA00)

#define GColorIslamicGreen (GColor8) { \ .argb = GColorIslamicGreenARGB8 \ }

[GColorIslamicGreen](https://developer.repebble.com/tools/color-picker/#00AA00)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorJaegerGreen (GColor8){.argb=GColorJaegerGreenARGB8}

[GColorJaegerGreen](https://developer.repebble.com/tools/color-picker/#00AA55)

#define GColorJaegerGreen (GColor8){.argb=GColorJaegerGreenARGB8}

[GColorJaegerGreen](https://developer.repebble.com/tools/color-picker/#00AA55)

#define GColorJaegerGreen (GColor8) { \ .argb = GColorJaegerGreenARGB8 \ }

[GColorJaegerGreen](https://developer.repebble.com/tools/color-picker/#00AA55)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorTiffanyBlue (GColor8){.argb=GColorTiffanyBlueARGB8}

[GColorTiffanyBlue](https://developer.repebble.com/tools/color-picker/#00AAAA)

#define GColorTiffanyBlue (GColor8){.argb=GColorTiffanyBlueARGB8}

[GColorTiffanyBlue](https://developer.repebble.com/tools/color-picker/#00AAAA)

#define GColorTiffanyBlue (GColor8) { \ .argb = GColorTiffanyBlueARGB8 \ }

[GColorTiffanyBlue](https://developer.repebble.com/tools/color-picker/#00AAAA)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorVividCerulean (GColor8){.argb=GColorVividCeruleanARGB8}

[GColorVividCerulean](https://developer.repebble.com/tools/color-picker/#00AAFF)

#define GColorVividCerulean (GColor8){.argb=GColorVividCeruleanARGB8}

[GColorVividCerulean](https://developer.repebble.com/tools/color-picker/#00AAFF)

#define GColorVividCerulean (GColor8) { \ .argb = GColorVividCeruleanARGB8 \ }

[GColorVividCerulean](https://developer.repebble.com/tools/color-picker/#00AAFF)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorGreen (GColor8){.argb=GColorGreenARGB8}

[GColorGreen](https://developer.repebble.com/tools/color-picker/#00FF00)

#define GColorGreen (GColor8){.argb=GColorGreenARGB8}

[GColorGreen](https://developer.repebble.com/tools/color-picker/#00FF00)

#define GColorGreen (GColor8) { \ .argb = GColorGreenARGB8 \ }

[GColorGreen](https://developer.repebble.com/tools/color-picker/#00FF00)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorMalachite (GColor8){.argb=GColorMalachiteARGB8}

[GColorMalachite](https://developer.repebble.com/tools/color-picker/#00FF55)

#define GColorMalachite (GColor8){.argb=GColorMalachiteARGB8}

[GColorMalachite](https://developer.repebble.com/tools/color-picker/#00FF55)

#define GColorMalachite (GColor8) { \ .argb = GColorMalachiteARGB8 \ }

[GColorMalachite](https://developer.repebble.com/tools/color-picker/#00FF55)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorMediumSpringGreen (GColor8){.argb=GColorMediumSpringGreenARGB8}

[GColorMediumSpringGreen](https://developer.repebble.com/tools/color-picker/#00FFAA)

#define GColorMediumSpringGreen (GColor8){.argb=GColorMediumSpringGreenARGB8}

[GColorMediumSpringGreen](https://developer.repebble.com/tools/color-picker/#00FFAA)

#define GColorMediumSpringGreen (GColor8) { \ .argb = GColorMediumSpringGreenARGB8 \ }

[GColorMediumSpringGreen](https://developer.repebble.com/tools/color-picker/#00FFAA)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorCyan (GColor8){.argb=GColorCyanARGB8}

[GColorCyan](https://developer.repebble.com/tools/color-picker/#00FFFF)

#define GColorCyan (GColor8){.argb=GColorCyanARGB8}

[GColorCyan](https://developer.repebble.com/tools/color-picker/#00FFFF)

#define GColorCyan (GColor8) { \ .argb = GColorCyanARGB8 \ }

[GColorCyan](https://developer.repebble.com/tools/color-picker/#00FFFF)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorBulgarianRose (GColor8){.argb=GColorBulgarianRoseARGB8}

[GColorBulgarianRose](https://developer.repebble.com/tools/color-picker/#550000)

#define GColorBulgarianRose (GColor8){.argb=GColorBulgarianRoseARGB8}

[GColorBulgarianRose](https://developer.repebble.com/tools/color-picker/#550000)

#define GColorBulgarianRose (GColor8) { \ .argb = GColorBulgarianRoseARGB8 \ }

[GColorBulgarianRose](https://developer.repebble.com/tools/color-picker/#550000)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorImperialPurple (GColor8){.argb=GColorImperialPurpleARGB8}

[GColorImperialPurple](https://developer.repebble.com/tools/color-picker/#550055)

#define GColorImperialPurple (GColor8){.argb=GColorImperialPurpleARGB8}

[GColorImperialPurple](https://developer.repebble.com/tools/color-picker/#550055)

#define GColorImperialPurple (GColor8) { \ .argb = GColorImperialPurpleARGB8 \ }

[GColorImperialPurple](https://developer.repebble.com/tools/color-picker/#550055)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorIndigo (GColor8){.argb=GColorIndigoARGB8}

[GColorIndigo](https://developer.repebble.com/tools/color-picker/#5500AA)

#define GColorIndigo (GColor8){.argb=GColorIndigoARGB8}

[GColorIndigo](https://developer.repebble.com/tools/color-picker/#5500AA)

#define GColorIndigo (GColor8) { \ .argb = GColorIndigoARGB8 \ }

[GColorIndigo](https://developer.repebble.com/tools/color-picker/#5500AA)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorElectricUltramarine (GColor8){.argb=GColorElectricUltramarineARGB8}

[GColorElectricUltramarine](https://developer.repebble.com/tools/color-picker/#5500FF)

#define GColorElectricUltramarine (GColor8){.argb=GColorElectricUltramarineARGB8}

[GColorElectricUltramarine](https://developer.repebble.com/tools/color-picker/#5500FF)

#define GColorElectricUltramarine (GColor8) { \ .argb = GColorElectricUltramarineARGB8 \ }

[GColorElectricUltramarine](https://developer.repebble.com/tools/color-picker/#5500FF)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorArmyGreen (GColor8){.argb=GColorArmyGreenARGB8}

[GColorArmyGreen](https://developer.repebble.com/tools/color-picker/#555500)

#define GColorArmyGreen (GColor8){.argb=GColorArmyGreenARGB8}

[GColorArmyGreen](https://developer.repebble.com/tools/color-picker/#555500)

#define GColorArmyGreen (GColor8) { \ .argb = GColorArmyGreenARGB8 \ }

[GColorArmyGreen](https://developer.repebble.com/tools/color-picker/#555500)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorDarkGray (GColor8){.argb=GColorDarkGrayARGB8}

[GColorDarkGray](https://developer.repebble.com/tools/color-picker/#555555)

#define GColorDarkGray (GColor8){.argb=GColorDarkGrayARGB8}

[GColorDarkGray](https://developer.repebble.com/tools/color-picker/#555555)

#define GColorDarkGray (GColor8) { \ .argb = GColorDarkGrayARGB8 \ }

[GColorDarkGray](https://developer.repebble.com/tools/color-picker/#555555)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorLiberty (GColor8){.argb=GColorLibertyARGB8}

[GColorLiberty](https://developer.repebble.com/tools/color-picker/#5555AA)

#define GColorLiberty (GColor8){.argb=GColorLibertyARGB8}

[GColorLiberty](https://developer.repebble.com/tools/color-picker/#5555AA)

#define GColorLiberty (GColor8) { \ .argb = GColorLibertyARGB8 \ }

[GColorLiberty](https://developer.repebble.com/tools/color-picker/#5555AA)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorVeryLightBlue (GColor8){.argb=GColorVeryLightBlueARGB8}

[GColorVeryLightBlue](https://developer.repebble.com/tools/color-picker/#5555FF)

#define GColorVeryLightBlue (GColor8){.argb=GColorVeryLightBlueARGB8}

[GColorVeryLightBlue](https://developer.repebble.com/tools/color-picker/#5555FF)

#define GColorVeryLightBlue (GColor8) { \ .argb = GColorVeryLightBlueARGB8 \ }

[GColorVeryLightBlue](https://developer.repebble.com/tools/color-picker/#5555FF)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorKellyGreen (GColor8){.argb=GColorKellyGreenARGB8}

[GColorKellyGreen](https://developer.repebble.com/tools/color-picker/#55AA00)

#define GColorKellyGreen (GColor8){.argb=GColorKellyGreenARGB8}

[GColorKellyGreen](https://developer.repebble.com/tools/color-picker/#55AA00)

#define GColorKellyGreen (GColor8) { \ .argb = GColorKellyGreenARGB8 \ }

[GColorKellyGreen](https://developer.repebble.com/tools/color-picker/#55AA00)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorMayGreen (GColor8){.argb=GColorMayGreenARGB8}

[GColorMayGreen](https://developer.repebble.com/tools/color-picker/#55AA55)

#define GColorMayGreen (GColor8){.argb=GColorMayGreenARGB8}

[GColorMayGreen](https://developer.repebble.com/tools/color-picker/#55AA55)

#define GColorMayGreen (GColor8) { \ .argb = GColorMayGreenARGB8 \ }

[GColorMayGreen](https://developer.repebble.com/tools/color-picker/#55AA55)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorCadetBlue (GColor8){.argb=GColorCadetBlueARGB8}

[GColorCadetBlue](https://developer.repebble.com/tools/color-picker/#55AAAA)

#define GColorCadetBlue (GColor8){.argb=GColorCadetBlueARGB8}

[GColorCadetBlue](https://developer.repebble.com/tools/color-picker/#55AAAA)

#define GColorCadetBlue (GColor8) { \ .argb = GColorCadetBlueARGB8 \ }

[GColorCadetBlue](https://developer.repebble.com/tools/color-picker/#55AAAA)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorPictonBlue (GColor8){.argb=GColorPictonBlueARGB8}

[GColorPictonBlue](https://developer.repebble.com/tools/color-picker/#55AAFF)

#define GColorPictonBlue (GColor8){.argb=GColorPictonBlueARGB8}

[GColorPictonBlue](https://developer.repebble.com/tools/color-picker/#55AAFF)

#define GColorPictonBlue (GColor8) { \ .argb = GColorPictonBlueARGB8 \ }

[GColorPictonBlue](https://developer.repebble.com/tools/color-picker/#55AAFF)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorBrightGreen (GColor8){.argb=GColorBrightGreenARGB8}

[GColorBrightGreen](https://developer.repebble.com/tools/color-picker/#55FF00)

#define GColorBrightGreen (GColor8){.argb=GColorBrightGreenARGB8}

[GColorBrightGreen](https://developer.repebble.com/tools/color-picker/#55FF00)

#define GColorBrightGreen (GColor8) { \ .argb = GColorBrightGreenARGB8 \ }

[GColorBrightGreen](https://developer.repebble.com/tools/color-picker/#55FF00)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorScreaminGreen (GColor8){.argb=GColorScreaminGreenARGB8}

[GColorScreaminGreen](https://developer.repebble.com/tools/color-picker/#55FF55)

#define GColorScreaminGreen (GColor8){.argb=GColorScreaminGreenARGB8}

[GColorScreaminGreen](https://developer.repebble.com/tools/color-picker/#55FF55)

#define GColorScreaminGreen (GColor8) { \ .argb = GColorScreaminGreenARGB8 \ }

[GColorScreaminGreen](https://developer.repebble.com/tools/color-picker/#55FF55)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorMediumAquamarine (GColor8){.argb=GColorMediumAquamarineARGB8}

[GColorMediumAquamarine](https://developer.repebble.com/tools/color-picker/#55FFAA)

#define GColorMediumAquamarine (GColor8){.argb=GColorMediumAquamarineARGB8}

[GColorMediumAquamarine](https://developer.repebble.com/tools/color-picker/#55FFAA)

#define GColorMediumAquamarine (GColor8) { \ .argb = GColorMediumAquamarineARGB8 \ }

[GColorMediumAquamarine](https://developer.repebble.com/tools/color-picker/#55FFAA)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorElectricBlue (GColor8){.argb=GColorElectricBlueARGB8}

[GColorElectricBlue](https://developer.repebble.com/tools/color-picker/#55FFFF)

#define GColorElectricBlue (GColor8){.argb=GColorElectricBlueARGB8}

[GColorElectricBlue](https://developer.repebble.com/tools/color-picker/#55FFFF)

#define GColorElectricBlue (GColor8) { \ .argb = GColorElectricBlueARGB8 \ }

[GColorElectricBlue](https://developer.repebble.com/tools/color-picker/#55FFFF)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorDarkCandyAppleRed (GColor8){.argb=GColorDarkCandyAppleRedARGB8}

[GColorDarkCandyAppleRed](https://developer.repebble.com/tools/color-picker/#AA0000)

#define GColorDarkCandyAppleRed (GColor8){.argb=GColorDarkCandyAppleRedARGB8}

[GColorDarkCandyAppleRed](https://developer.repebble.com/tools/color-picker/#AA0000)

#define GColorDarkCandyAppleRed (GColor8) { \ .argb = GColorDarkCandyAppleRedARGB8 \ }

[GColorDarkCandyAppleRed](https://developer.repebble.com/tools/color-picker/#AA0000)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorJazzberryJam (GColor8){.argb=GColorJazzberryJamARGB8}

[GColorJazzberryJam](https://developer.repebble.com/tools/color-picker/#AA0055)

#define GColorJazzberryJam (GColor8){.argb=GColorJazzberryJamARGB8}

[GColorJazzberryJam](https://developer.repebble.com/tools/color-picker/#AA0055)

#define GColorJazzberryJam (GColor8) { \ .argb = GColorJazzberryJamARGB8 \ }

[GColorJazzberryJam](https://developer.repebble.com/tools/color-picker/#AA0055)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorPurple (GColor8){.argb=GColorPurpleARGB8}

[GColorPurple](https://developer.repebble.com/tools/color-picker/#AA00AA)

#define GColorPurple (GColor8){.argb=GColorPurpleARGB8}

[GColorPurple](https://developer.repebble.com/tools/color-picker/#AA00AA)

#define GColorPurple (GColor8) { \ .argb = GColorPurpleARGB8 \ }

[GColorPurple](https://developer.repebble.com/tools/color-picker/#AA00AA)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorVividViolet (GColor8){.argb=GColorVividVioletARGB8}

[GColorVividViolet](https://developer.repebble.com/tools/color-picker/#AA00FF)

#define GColorVividViolet (GColor8){.argb=GColorVividVioletARGB8}

[GColorVividViolet](https://developer.repebble.com/tools/color-picker/#AA00FF)

#define GColorVividViolet (GColor8) { \ .argb = GColorVividVioletARGB8 \ }

[GColorVividViolet](https://developer.repebble.com/tools/color-picker/#AA00FF)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorWindsorTan (GColor8){.argb=GColorWindsorTanARGB8}

[GColorWindsorTan](https://developer.repebble.com/tools/color-picker/#AA5500)

#define GColorWindsorTan (GColor8){.argb=GColorWindsorTanARGB8}

[GColorWindsorTan](https://developer.repebble.com/tools/color-picker/#AA5500)

#define GColorWindsorTan (GColor8) { \ .argb = GColorWindsorTanARGB8 \ }

[GColorWindsorTan](https://developer.repebble.com/tools/color-picker/#AA5500)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorRoseVale (GColor8){.argb=GColorRoseValeARGB8}

[GColorRoseVale](https://developer.repebble.com/tools/color-picker/#AA5555)

#define GColorRoseVale (GColor8){.argb=GColorRoseValeARGB8}

[GColorRoseVale](https://developer.repebble.com/tools/color-picker/#AA5555)

#define GColorRoseVale (GColor8) { \ .argb = GColorRoseValeARGB8 \ }

[GColorRoseVale](https://developer.repebble.com/tools/color-picker/#AA5555)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorPurpureus (GColor8){.argb=GColorPurpureusARGB8}

[GColorPurpureus](https://developer.repebble.com/tools/color-picker/#AA55AA)

#define GColorPurpureus (GColor8){.argb=GColorPurpureusARGB8}

[GColorPurpureus](https://developer.repebble.com/tools/color-picker/#AA55AA)

#define GColorPurpureus (GColor8) { \ .argb = GColorPurpureusARGB8 \ }

[GColorPurpureus](https://developer.repebble.com/tools/color-picker/#AA55AA)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorLavenderIndigo (GColor8){.argb=GColorLavenderIndigoARGB8}

[GColorLavenderIndigo](https://developer.repebble.com/tools/color-picker/#AA55FF)

#define GColorLavenderIndigo (GColor8){.argb=GColorLavenderIndigoARGB8}

[GColorLavenderIndigo](https://developer.repebble.com/tools/color-picker/#AA55FF)

#define GColorLavenderIndigo (GColor8) { \ .argb = GColorLavenderIndigoARGB8 \ }

[GColorLavenderIndigo](https://developer.repebble.com/tools/color-picker/#AA55FF)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorLimerick (GColor8){.argb=GColorLimerickARGB8}

[GColorLimerick](https://developer.repebble.com/tools/color-picker/#AAAA00)

#define GColorLimerick (GColor8){.argb=GColorLimerickARGB8}

[GColorLimerick](https://developer.repebble.com/tools/color-picker/#AAAA00)

#define GColorLimerick (GColor8) { \ .argb = GColorLimerickARGB8 \ }

[GColorLimerick](https://developer.repebble.com/tools/color-picker/#AAAA00)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorBrass (GColor8){.argb=GColorBrassARGB8}

[GColorBrass](https://developer.repebble.com/tools/color-picker/#AAAA55)

#define GColorBrass (GColor8){.argb=GColorBrassARGB8}

[GColorBrass](https://developer.repebble.com/tools/color-picker/#AAAA55)

#define GColorBrass (GColor8) { \ .argb = GColorBrassARGB8 \ }

[GColorBrass](https://developer.repebble.com/tools/color-picker/#AAAA55)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorLightGray (GColor8){.argb=GColorLightGrayARGB8}

[GColorLightGray](https://developer.repebble.com/tools/color-picker/#AAAAAA)

#define GColorLightGray (GColor8){.argb=GColorLightGrayARGB8}

[GColorLightGray](https://developer.repebble.com/tools/color-picker/#AAAAAA)

#define GColorLightGray (GColor8) { \ .argb = GColorLightGrayARGB8 \ }

[GColorLightGray](https://developer.repebble.com/tools/color-picker/#AAAAAA)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorBabyBlueEyes (GColor8){.argb=GColorBabyBlueEyesARGB8}

[GColorBabyBlueEyes](https://developer.repebble.com/tools/color-picker/#AAAAFF)

#define GColorBabyBlueEyes (GColor8){.argb=GColorBabyBlueEyesARGB8}

[GColorBabyBlueEyes](https://developer.repebble.com/tools/color-picker/#AAAAFF)

#define GColorBabyBlueEyes (GColor8) { \ .argb = GColorBabyBlueEyesARGB8 \ }

[GColorBabyBlueEyes](https://developer.repebble.com/tools/color-picker/#AAAAFF)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorSpringBud (GColor8){.argb=GColorSpringBudARGB8}

[GColorSpringBud](https://developer.repebble.com/tools/color-picker/#AAFF00)

#define GColorSpringBud (GColor8){.argb=GColorSpringBudARGB8}

[GColorSpringBud](https://developer.repebble.com/tools/color-picker/#AAFF00)

#define GColorSpringBud (GColor8) { \ .argb = GColorSpringBudARGB8 \ }

[GColorSpringBud](https://developer.repebble.com/tools/color-picker/#AAFF00)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorInchworm (GColor8){.argb=GColorInchwormARGB8}

[GColorInchworm](https://developer.repebble.com/tools/color-picker/#AAFF55)

#define GColorInchworm (GColor8){.argb=GColorInchwormARGB8}

[GColorInchworm](https://developer.repebble.com/tools/color-picker/#AAFF55)

#define GColorInchworm (GColor8) { \ .argb = GColorInchwormARGB8 \ }

[GColorInchworm](https://developer.repebble.com/tools/color-picker/#AAFF55)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorMintGreen (GColor8){.argb=GColorMintGreenARGB8}

[GColorMintGreen](https://developer.repebble.com/tools/color-picker/#AAFFAA)

#define GColorMintGreen (GColor8){.argb=GColorMintGreenARGB8}

[GColorMintGreen](https://developer.repebble.com/tools/color-picker/#AAFFAA)

#define GColorMintGreen (GColor8) { \ .argb = GColorMintGreenARGB8 \ }

[GColorMintGreen](https://developer.repebble.com/tools/color-picker/#AAFFAA)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorCeleste (GColor8){.argb=GColorCelesteARGB8}

[GColorCeleste](https://developer.repebble.com/tools/color-picker/#AAFFFF)

#define GColorCeleste (GColor8){.argb=GColorCelesteARGB8}

[GColorCeleste](https://developer.repebble.com/tools/color-picker/#AAFFFF)

#define GColorCeleste (GColor8) { \ .argb = GColorCelesteARGB8 \ }

[GColorCeleste](https://developer.repebble.com/tools/color-picker/#AAFFFF)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorRed (GColor8){.argb=GColorRedARGB8}

[GColorRed](https://developer.repebble.com/tools/color-picker/#FF0000)

#define GColorRed (GColor8){.argb=GColorRedARGB8}

[GColorRed](https://developer.repebble.com/tools/color-picker/#FF0000)

#define GColorRed (GColor8) { \ .argb = GColorRedARGB8 \ }

[GColorRed](https://developer.repebble.com/tools/color-picker/#FF0000)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorFolly (GColor8){.argb=GColorFollyARGB8}

[GColorFolly](https://developer.repebble.com/tools/color-picker/#FF0055)

#define GColorFolly (GColor8){.argb=GColorFollyARGB8}

[GColorFolly](https://developer.repebble.com/tools/color-picker/#FF0055)

#define GColorFolly (GColor8) { \ .argb = GColorFollyARGB8 \ }

[GColorFolly](https://developer.repebble.com/tools/color-picker/#FF0055)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorFashionMagenta (GColor8){.argb=GColorFashionMagentaARGB8}

[GColorFashionMagenta](https://developer.repebble.com/tools/color-picker/#FF00AA)

#define GColorFashionMagenta (GColor8){.argb=GColorFashionMagentaARGB8}

[GColorFashionMagenta](https://developer.repebble.com/tools/color-picker/#FF00AA)

#define GColorFashionMagenta (GColor8) { \ .argb = GColorFashionMagentaARGB8 \ }

[GColorFashionMagenta](https://developer.repebble.com/tools/color-picker/#FF00AA)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorMagenta (GColor8){.argb=GColorMagentaARGB8}

[GColorMagenta](https://developer.repebble.com/tools/color-picker/#FF00FF)

#define GColorMagenta (GColor8){.argb=GColorMagentaARGB8}

[GColorMagenta](https://developer.repebble.com/tools/color-picker/#FF00FF)

#define GColorMagenta (GColor8) { \ .argb = GColorMagentaARGB8 \ }

[GColorMagenta](https://developer.repebble.com/tools/color-picker/#FF00FF)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorOrange (GColor8){.argb=GColorOrangeARGB8}

[GColorOrange](https://developer.repebble.com/tools/color-picker/#FF5500)

#define GColorOrange (GColor8){.argb=GColorOrangeARGB8}

[GColorOrange](https://developer.repebble.com/tools/color-picker/#FF5500)

#define GColorOrange (GColor8) { \ .argb = GColorOrangeARGB8 \ }

[GColorOrange](https://developer.repebble.com/tools/color-picker/#FF5500)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorSunsetOrange (GColor8){.argb=GColorSunsetOrangeARGB8}

[GColorSunsetOrange](https://developer.repebble.com/tools/color-picker/#FF5555)

#define GColorSunsetOrange (GColor8){.argb=GColorSunsetOrangeARGB8}

[GColorSunsetOrange](https://developer.repebble.com/tools/color-picker/#FF5555)

#define GColorSunsetOrange (GColor8) { \ .argb = GColorSunsetOrangeARGB8 \ }

[GColorSunsetOrange](https://developer.repebble.com/tools/color-picker/#FF5555)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorBrilliantRose (GColor8){.argb=GColorBrilliantRoseARGB8}

[GColorBrilliantRose](https://developer.repebble.com/tools/color-picker/#FF55AA)

#define GColorBrilliantRose (GColor8){.argb=GColorBrilliantRoseARGB8}

[GColorBrilliantRose](https://developer.repebble.com/tools/color-picker/#FF55AA)

#define GColorBrilliantRose (GColor8) { \ .argb = GColorBrilliantRoseARGB8 \ }

[GColorBrilliantRose](https://developer.repebble.com/tools/color-picker/#FF55AA)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorShockingPink (GColor8){.argb=GColorShockingPinkARGB8}

[GColorShockingPink](https://developer.repebble.com/tools/color-picker/#FF55FF)

#define GColorShockingPink (GColor8){.argb=GColorShockingPinkARGB8}

[GColorShockingPink](https://developer.repebble.com/tools/color-picker/#FF55FF)

#define GColorShockingPink (GColor8) { \ .argb = GColorShockingPinkARGB8 \ }

[GColorShockingPink](https://developer.repebble.com/tools/color-picker/#FF55FF)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorChromeYellow (GColor8){.argb=GColorChromeYellowARGB8}

[GColorChromeYellow](https://developer.repebble.com/tools/color-picker/#FFAA00)

#define GColorChromeYellow (GColor8){.argb=GColorChromeYellowARGB8}

[GColorChromeYellow](https://developer.repebble.com/tools/color-picker/#FFAA00)

#define GColorChromeYellow (GColor8) { \ .argb = GColorChromeYellowARGB8 \ }

[GColorChromeYellow](https://developer.repebble.com/tools/color-picker/#FFAA00)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorRajah (GColor8){.argb=GColorRajahARGB8}

[GColorRajah](https://developer.repebble.com/tools/color-picker/#FFAA55)

#define GColorRajah (GColor8){.argb=GColorRajahARGB8}

[GColorRajah](https://developer.repebble.com/tools/color-picker/#FFAA55)

#define GColorRajah (GColor8) { \ .argb = GColorRajahARGB8 \ }

[GColorRajah](https://developer.repebble.com/tools/color-picker/#FFAA55)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorMelon (GColor8){.argb=GColorMelonARGB8}

[GColorMelon](https://developer.repebble.com/tools/color-picker/#FFAAAA)

#define GColorMelon (GColor8){.argb=GColorMelonARGB8}

[GColorMelon](https://developer.repebble.com/tools/color-picker/#FFAAAA)

#define GColorMelon (GColor8) { \ .argb = GColorMelonARGB8 \ }

[GColorMelon](https://developer.repebble.com/tools/color-picker/#FFAAAA)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorRichBrilliantLavender (GColor8){.argb=GColorRichBrilliantLavenderARGB8}

[GColorRichBrilliantLavender](https://developer.repebble.com/tools/color-picker/#FFAAFF)

#define GColorRichBrilliantLavender (GColor8){.argb=GColorRichBrilliantLavenderARGB8}

[GColorRichBrilliantLavender](https://developer.repebble.com/tools/color-picker/#FFAAFF)

#define GColorRichBrilliantLavender (GColor8) { \ .argb = GColorRichBrilliantLavenderARGB8 \ }

[GColorRichBrilliantLavender](https://developer.repebble.com/tools/color-picker/#FFAAFF)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorYellow (GColor8){.argb=GColorYellowARGB8}

[GColorYellow](https://developer.repebble.com/tools/color-picker/#FFFF00)

#define GColorYellow (GColor8){.argb=GColorYellowARGB8}

[GColorYellow](https://developer.repebble.com/tools/color-picker/#FFFF00)

#define GColorYellow (GColor8) { \ .argb = GColorYellowARGB8 \ }

[GColorYellow](https://developer.repebble.com/tools/color-picker/#FFFF00)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorIcterine (GColor8){.argb=GColorIcterineARGB8}

[GColorIcterine](https://developer.repebble.com/tools/color-picker/#FFFF55)

#define GColorIcterine (GColor8){.argb=GColorIcterineARGB8}

[GColorIcterine](https://developer.repebble.com/tools/color-picker/#FFFF55)

#define GColorIcterine (GColor8) { \ .argb = GColorIcterineARGB8 \ }

[GColorIcterine](https://developer.repebble.com/tools/color-picker/#FFFF55)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorPastelYellow (GColor8){.argb=GColorPastelYellowARGB8}

[GColorPastelYellow](https://developer.repebble.com/tools/color-picker/#FFFFAA)

#define GColorPastelYellow (GColor8){.argb=GColorPastelYellowARGB8}

[GColorPastelYellow](https://developer.repebble.com/tools/color-picker/#FFFFAA)

#define GColorPastelYellow (GColor8) { \ .argb = GColorPastelYellowARGB8 \ }

[GColorPastelYellow](https://developer.repebble.com/tools/color-picker/#FFFFAA)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorWhite (GColor8){.argb=GColorWhiteARGB8}

[GColorWhite](https://developer.repebble.com/tools/color-picker/#FFFFFF)

#define GColorWhite (GColor8){.argb=GColorWhiteARGB8}

[GColorWhite](https://developer.repebble.com/tools/color-picker/#FFFFFF)

#define GColorWhite (GColor8) { \ .argb = GColorWhiteARGB8 \ }

[GColorWhite](https://developer.repebble.com/tools/color-picker/#FFFFFF)

#define GColorClearARGB8 ((uint8\_t)0b00000000)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorClear ((GColor8){.argb=GColorClearARGB8})

#define GColorClear ((GColor8){.argb=GColorClearARGB8})

#define GColorClear ((GColor8){.argb = GColorClearARGB8})


---


---

# Draw Commands

Source: https://developer.repebble.com/docs/c/Graphics/Draw_Commands/

Pebble Draw Commands are a way to encode arbitrary path draw and fill calls in binary format, so that vector-like graphics can be represented on the watch.

These draw commands can be loaded from resources, manipulated in place and drawn to the current graphics context. Each [GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) can be an arbitrary path or a circle with optional fill or stroke. The stroke width and color of the stroke and fill are also encoded within the [GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand). Paths can can be drawn open or closed.

All aspects of a draw command can be modified, except for the number of points in a path (a circle only has one point, the center).

Draw commands are grouped into a [GDrawCommandList](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandList), which can be drawn all at once. Each individual [GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) can be accessed from a [GDrawCommandList](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandList) for modification.

A [GDrawCommandList](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandList) forms the basis for [GDrawCommandImage](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandImage) and [GDrawCommandFrame](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandFrame) objects. A [GDrawCommandImage](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandImage) represents a static image and can be represented by the PDC file format and can be loaded as a resource.

Once you have a [GDrawCommandImage](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandImage) loaded in memory you can draw it on the screen in a [LayerUpdateProc](https://developer.repebble.com/docs/c/User_Interface/Layers.md#LayerUpdateProc) with the [gdraw\_command\_image\_draw()](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#gdraw_command_image_draw).

A [GDrawCommandFrame](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandFrame) represents a single frame of an animated sequence, with multiple frames making up a single [GDrawCommandSequence](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandSequence), which can also be stored as a PDC and loaded as a resource.

To draw a [GDrawCommandSequence](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandSequence), use the [gdraw\_command\_sequence\_get\_frame\_by\_elapsed()](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#gdraw_command_sequence_get_frame_by_elapsed) to obtain the current [GDrawCommandFrame](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandFrame) and [gdraw\_command\_frame\_draw()](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#gdraw_command_frame_draw) to draw it.

Draw commands also allow access to drawing with sub-pixel precision. The points are treated as Fixed point types in the format 13.3, so that 1/8th of a pixel precision is possible. Only the points in draw commands of the type GDrawCommandTypePrecisePath will be treated as higher precision.

## Function Documentation

void gdraw\_command\_draw(GContext \* ctx, [GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) \* command)

Draw a command.

#### Parameters
 ctx

The destination graphics context in which to draw

 command

[GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) to draw

[GDrawCommandType](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandType) gdraw\_command\_get\_type([GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) \* command)

Get the command type.

#### Parameters
 command

[GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) from which to get the type

#### Returns

The type of the given [GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand)

void gdraw\_command\_set\_fill\_color([GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) \* command, GColor fill\_color)

Set the fill color of a command.

#### Parameters
 command

ref DrawCommand for which to set the fill color

 fill\_color

GColor to set for the fill

GColor gdraw\_command\_get\_fill\_color([GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) \* command)

Get the fill color of a command.

#### Parameters
 command

[GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) from which to get the fill color

#### Returns

fill color of the given [GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand)

void gdraw\_command\_set\_stroke\_color([GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) \* command, GColor stroke\_color)

Set the stroke color of a command.

#### Parameters
 command

[GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) for which to set the stroke color

 stroke\_color

GColor to set for the stroke

GColor gdraw\_command\_get\_stroke\_color([GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) \* command)

Get the stroke color of a command.

#### Parameters
 command

[GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) from which to get the stroke color

#### Returns

The stroke color of the given [GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand)

void gdraw\_command\_set\_stroke\_width([GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) \* command, uint8\_t stroke\_width)

Set the stroke width of a command.

#### Parameters
 command

[GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) for which to set the stroke width

 stroke\_width

stroke width to set for the command

uint8\_t gdraw\_command\_get\_stroke\_width([GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) \* command)

Get the stroke width of a command.

#### Parameters
 command

[GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) from which to get the stroke width

#### Returns

The stroke width of the given [GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand)

[uint16\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint16_t) gdraw\_command\_get\_num\_points([GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) \* command)

Get the number of points in a command.

void gdraw\_command\_set\_point([GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) \* command, [uint16\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint16_t) point\_idx, [GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) point)

Set the value of the point in a command at the specified index.

#### Parameters
 command

[GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) for which to set the value of a point

 point\_idx

Index of the point to set the value for

 point

new point value to set

[GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) gdraw\_command\_get\_point([GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) \* command, [uint16\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint16_t) point\_idx)

Get the value of a point in a command from the specified index.

##### Note

The index **must** be less than the number of points

#### Parameters
 command

[GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) from which to get a point

 point\_idx

The index to get the point for

#### Returns

The point in the [GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) specified by point\_idx

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

void gdraw\_command\_set\_radius([GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) \* command, [uint16\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint16_t) radius)

Set the radius of a circle command.

##### Note

This only works for commands of type GDrawCommandCircle

#### Parameters
 command

[GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) from which to set the circle radius

 radius

The radius to set for the circle.

void gdraw\_command\_set\_radius([GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) \* command, [uint16\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint16_t) radius)

Set the radius of a circle command.

##### Note

This only works for commands of type GDrawCommandCircle

#### Parameters
 command

[GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) from which to set the circle radius

 radius

The radius to set for the circle.

void gdraw\_command\_set\_radius([GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) \* command, [uint16\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint16_t) radius)

Set the radius of a circle command.

##### Note

This only works for commands of type GDrawCommandTypeCircle

#### Parameters
 command

[GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) from which to set the circle radius

 radius

The radius to set for the circle.

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

[uint16\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint16_t) gdraw\_command\_get\_radius([GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) \* command)

Get the radius of a circle command.

##### Note

this only works for commands of typeGDrawCommandCircle.

#### Parameters
 command

[GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) from which to get the circle radius

#### Returns

The radius in pixels if command is of type GDrawCommandCircle

[uint16\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint16_t) gdraw\_command\_get\_radius([GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) \* command)

Get the radius of a circle command.

##### Note

this only works for commands of typeGDrawCommandCircle.

#### Parameters
 command

[GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) from which to get the circle radius

#### Returns

The radius in pixels if command is of type GDrawCommandCircle

[uint16\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint16_t) gdraw\_command\_get\_radius([GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) \* command)

Get the radius of a circle command.

##### Note

this only works for commands of type GDrawCommandTypeCircle.

#### Parameters
 command

[GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) from which to get the circle radius

#### Returns

The radius in pixels if command is of type GDrawCommandTypeCircle

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

void gdraw\_command\_set\_path\_open([GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) \* command, bool path\_open)

Set the path of a stroke command to be open.

##### Note

This only works for commands of type GDrawCommandPath and GDrawCommandPrecisePath

#### Parameters
 command

[GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) for which to set the path open status

 path\_open

true if path should be hidden

void gdraw\_command\_set\_path\_open([GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) \* command, bool path\_open)

Set the path of a stroke command to be open.

##### Note

This only works for commands of type GDrawCommandPath and GDrawCommandPrecisePath

#### Parameters
 command

[GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) for which to set the path open status

 path\_open

true if path should be hidden

void gdraw\_command\_set\_path\_open([GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) \* command, bool path\_open)

Set the path of a stroke command to be open.

##### Note

This only works for commands of type GDrawCommandTypePath and GDrawCommandTypePrecisePath

#### Parameters
 command

[GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) for which to set the path open status

 path\_open

true if path should be hidden

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

bool gdraw\_command\_get\_path\_open([GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) \* command)

Return whether a stroke command path is open.

##### Note

This only works for commands of type GDrawCommandPath and GDrawCommandPrecisePath

#### Parameters
 command

[GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) from which to get the path open status

#### Returns

true if the path is open

bool gdraw\_command\_get\_path\_open([GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) \* command)

Return whether a stroke command path is open.

##### Note

This only works for commands of type GDrawCommandPath and GDrawCommandPrecisePath

#### Parameters
 command

[GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) from which to get the path open status

#### Returns

true if the path is open

bool gdraw\_command\_get\_path\_open([GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) \* command)

Return whether a stroke command path is open.

##### Note

This only works for commands of type GDrawCommandTypePath and GDrawCommandTypePrecisePath

#### Parameters
 command

[GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) from which to get the path open status

#### Returns

true if the path is open

void gdraw\_command\_set\_hidden([GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) \* command, bool hidden)

Set a command as hidden. This command will not be drawn when [gdraw\_command\_draw](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#gdraw_command_draw) is called with this command.

#### Parameters
 command

[GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) for which to set the hidden status

 hidden

true if command should be hidden

bool gdraw\_command\_get\_hidden([GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) \* command)

Return whether a command is hidden.

#### Parameters
 command

[GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) from which to get the hidden status

#### Returns

true if command is hidden

void gdraw\_command\_frame\_draw(GContext \* ctx, [GDrawCommandSequence](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandSequence) \* sequence, [GDrawCommandFrame](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandFrame) \* frame, [GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) offset)

Draw a frame.

#### Parameters
 ctx

The destination graphics context in which to draw

 sequence

The sequence from which the frame comes from (this is required)

 frame

Frame to draw

 offset

Offset from draw context origin to draw the frame

void gdraw\_command\_frame\_set\_duration([GDrawCommandFrame](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandFrame) \* frame, [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) duration)

Set the duration of the frame.

#### Parameters
 frame

[GDrawCommandFrame](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandFrame) for which to set the duration

 duration

duration of the frame in milliseconds

[uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) gdraw\_command\_frame\_get\_duration([GDrawCommandFrame](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandFrame) \* frame)

Get the duration of the frame.

#### Parameters
 frame

[GDrawCommandFrame](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandFrame) from which to get the duration

#### Returns

duration of the frame in milliseconds

[GDrawCommandImage](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandImage) \* gdraw\_command\_image\_create\_with\_resource([uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) resource\_id)

Creates a [GDrawCommandImage](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandImage) from the specified resource (PDC file)

#### Parameters
 resource\_id

Resource containing data to load and create [GDrawCommandImage](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandImage) from.

#### Returns

[GDrawCommandImage](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandImage) pointer if the resource was loaded, NULL otherwise

[GDrawCommandImage](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandImage) \* gdraw\_command\_image\_clone([GDrawCommandImage](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandImage) \* image)

Creates a [GDrawCommandImage](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandImage) as a copy from a given image.

#### Parameters
 image

Image to copy.

#### Returns

cloned image or NULL if the operation failed

void gdraw\_command\_image\_destroy([GDrawCommandImage](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandImage) \* image)

Deletes the [GDrawCommandImage](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandImage) structure and frees associated data.

#### Parameters
 image

Pointer to the image to free (delete)

void gdraw\_command\_image\_draw(GContext \* ctx, [GDrawCommandImage](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandImage) \* image, [GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) offset)

Draw an image.

#### Parameters
 ctx

The destination graphics context in which to draw

 image

Image to draw

 offset

Offset from draw context origin to draw the image

[GSize](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GSize) gdraw\_command\_image\_get\_bounds\_size([GDrawCommandImage](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandImage) \* image)

Get size of the bounding box surrounding all draw commands in the image. This bounding box can be used to set the graphics context or layer bounds when drawing the image.

#### Parameters
 image

[GDrawCommandImage](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandImage) from which to get the bounding box size

#### Returns

bounding box size

void gdraw\_command\_image\_set\_bounds\_size([GDrawCommandImage](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandImage) \* image, [GSize](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GSize) size)

Set size of the bounding box surrounding all draw commands in the image. This bounding box can be used to set the graphics context or layer bounds when drawing the image.

#### Parameters
 image

[GDrawCommandImage](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandImage) for which to set the bounding box size

 size

bounding box size

[GDrawCommandList](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandList) \* gdraw\_command\_image\_get\_command\_list([GDrawCommandImage](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandImage) \* image)

Get the command list of the image.

#### Parameters
 image

[GDrawCommandImage](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandImage) from which to get the command list

#### Returns

command list

void gdraw\_command\_list\_iterate([GDrawCommandList](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandList) \* command\_list, [GDrawCommandListIteratorCb](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandListIteratorCb) handle\_command, void \* callback\_context)

Iterate over all commands in a command list.

#### Parameters
 command\_list

[GDrawCommandList](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandList) over which to iterate

 handle\_command

iterator callback

 callback\_context

context pointer to be passed into the iterator callback

void gdraw\_command\_list\_draw(GContext \* ctx, [GDrawCommandList](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandList) \* command\_list)

Draw all commands in a command list.

#### Parameters
 ctx

The destination graphics context in which to draw

 command\_list

list of commands to draw

[GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) \* gdraw\_command\_list\_get\_command([GDrawCommandList](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandList) \* command\_list, [uint16\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint16_t) command\_idx)

Get the command at the specified index.

##### Note

the specified index must be less than the number of commands in the list

#### Parameters
 command\_list

[GDrawCommandList](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandList) from which to get a command

 command\_idx

index of the command to get

#### Returns

pointer to [GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) at the specified index

[uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) gdraw\_command\_list\_get\_num\_commands([GDrawCommandList](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandList) \* command\_list)

Get the number of commands in the list.

#### Parameters
 command\_list

[GDrawCommandList](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandList) from which to get the number of commands

#### Returns

number of commands in command list

[GDrawCommandSequence](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandSequence) \* gdraw\_command\_sequence\_create\_with\_resource([uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) resource\_id)

Creates a [GDrawCommandSequence](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandSequence) from the specified resource (PDC file)

#### Parameters
 resource\_id

Resource containing data to load and create [GDrawCommandSequence](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandSequence) from.

#### Returns

[GDrawCommandSequence](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandSequence) pointer if the resource was loaded, NULL otherwise

[GDrawCommandSequence](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandSequence) \* gdraw\_command\_sequence\_clone([GDrawCommandSequence](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandSequence) \* sequence)

Creates a [GDrawCommandSequence](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandSequence) as a copy from a given sequence.

#### Parameters
 sequence

Sequence to copy

#### Returns

cloned sequence or NULL if the operation failed

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

void gdraw\_command\_sequence\_destroy([GDrawCommandSequence](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandSequence) \* sequence)

Deletes the [GDrawCommandSequence](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandSequence) structure and frees associated data.

#### Parameters
 image

Pointer to the sequence to destroy

void gdraw\_command\_sequence\_destroy([GDrawCommandSequence](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandSequence) \* sequence)

Deletes the [GDrawCommandSequence](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandSequence) structure and frees associated data.

#### Parameters
 image

Pointer to the sequence to destroy

void gdraw\_command\_sequence\_destroy([GDrawCommandSequence](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandSequence) \* sequence)

Deletes the [GDrawCommandSequence](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandSequence) structure and frees associated data.

#### Parameters
 sequence

Pointer to the sequence to destroy

[GDrawCommandFrame](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandFrame) \* gdraw\_command\_sequence\_get\_frame\_by\_elapsed([GDrawCommandSequence](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandSequence) \* sequence, [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) elapsed\_ms)

Get the frame that should be shown after the specified amount of elapsed time The last frame will be returned if the elapsed time exceeds the total time.

#### Parameters
 sequence

[GDrawCommandSequence](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandSequence) from which to get the frame

 elapsed\_ms

elapsed time in milliseconds

#### Returns

pointer to [GDrawCommandFrame](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandFrame) that should be displayed at the elapsed time

[GDrawCommandFrame](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandFrame) \* gdraw\_command\_sequence\_get\_frame\_by\_index([GDrawCommandSequence](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandSequence) \* sequence, [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) index)

Get the frame at the specified index.

#### Parameters
 sequence

[GDrawCommandSequence](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandSequence) from which to get the frame

 index

Index of frame to get

#### Returns

pointer to [GDrawCommandFrame](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandFrame) at the specified index

[GSize](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GSize) gdraw\_command\_sequence\_get\_bounds\_size([GDrawCommandSequence](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandSequence) \* sequence)

Get the size of the bounding box surrounding all draw commands in the sequence. This bounding box can be used to set the graphics context or layer bounds when drawing the frames in the sequence.

#### Parameters
 sequence

[GDrawCommandSequence](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandSequence) from which to get the bounds

#### Returns

bounding box size

void gdraw\_command\_sequence\_set\_bounds\_size([GDrawCommandSequence](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandSequence) \* sequence, [GSize](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GSize) size)

Set size of the bounding box surrounding all draw commands in the sequence. This bounding box can be used to set the graphics context or layer bounds when drawing the frames in the sequence.

#### Parameters
 sequence

[GDrawCommandSequence](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandSequence) for which to set the bounds

 size

bounding box size

[uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) gdraw\_command\_sequence\_get\_play\_count([GDrawCommandSequence](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandSequence) \* sequence)

Get the play count of the sequence.

#### Parameters
 sequence

[GDrawCommandSequence](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandSequence) from which to get the play count

#### Returns

play count of sequence

void gdraw\_command\_sequence\_set\_play\_count([GDrawCommandSequence](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandSequence) \* sequence, [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) play\_count)

Set the play count of the sequence.

#### Parameters
 sequence

[GDrawCommandSequence](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandSequence) for which to set the play count

 play\_count

play count

[uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) gdraw\_command\_sequence\_get\_total\_duration([GDrawCommandSequence](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandSequence) \* sequence)

Get the total duration of the sequence.

#### Parameters
 sequence

[GDrawCommandSequence](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandSequence) from which to get the total duration

#### Returns

total duration of the sequence in milliseconds

[uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) gdraw\_command\_sequence\_get\_num\_frames([GDrawCommandSequence](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandSequence) \* sequence)

Get the number of frames in the sequence.

#### Parameters
 sequence

[GDrawCommandSequence](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandSequence) from which to get the number of frames

#### Returns

number of frames in the sequence

[GDrawCommandList](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandList) \* gdraw\_command\_frame\_get\_command\_list([GDrawCommandFrame](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandFrame) \* frame)

Get the command list of the frame.

#### Parameters
 frame

[GDrawCommandFrame](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandFrame) from which to get the command list

#### Returns

command list

## Enum Documentation

enum GDrawCommandType

#### Enumerators
GDrawCommandTypeInvalid

Invalid draw command type.

GDrawCommandTypePath

Arbitrary path draw command type.

GDrawCommandTypeCircle

Circle draw command type.

GDrawCommandTypePrecisePath

Arbitrary path drawn with sub-pixel precision (1/8th precision)

## Typedef Documentation

 typedef struct [GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) GDrawCommand

Draw commands are the basic building block of the draw command system, encoding the type of command to draw, the stroke width and color, fill color, and points that define the path (or center of a circle.

 typedef struct [GDrawCommandFrame](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandFrame) GDrawCommandFrame

Draw command frames contain a list of commands to draw for that frame and a duration, indicating the length of time for which the frame should be drawn in an animation sequence. Frames form the building blocks of a [GDrawCommandSequence](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandSequence), which consists of multiple frames.

 typedef struct [GDrawCommandImage](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandImage) GDrawCommandImage

Draw command images contain a list of commands that can be drawn. An image can be loaded from PDC file data.

 typedef struct [GDrawCommandList](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandList) GDrawCommandList

Draw command lists contain a list of commands that can be iterated over and drawn all at once.

 typedef bool(\* GDrawCommandListIteratorCb)(GDrawCommand \*command, uint32\_t index, void \*context) 

Callback for iterating over draw command list.

#### Parameters
 command

current [GDrawCommand](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommand) in iteration

 index

index of the current command in the list

 context

context pointer for the iteration operation

#### Returns

true if the iteration should continue after this command is processed

 typedef struct [GDrawCommandSequence](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandSequence) GDrawCommandSequence

Draw command sequences allow the animation of frames over time. Each sequence has a list of frames that can be accessed by the elapsed duration of the animation (not maintained internally) or by index. Sequences can be loaded from PDC file data.


---


---

# Drawing Paths

Source: https://developer.repebble.com/docs/c/Graphics/Drawing_Paths/

Functions to draw polygons into a graphics context

Code example:

```
static GPath \*s\_my\_path\_ptr = NULL;static const GPathInfo BOLT\_PATH\_INFO = {.num\_points = 6,.points = (GPoint []) {{21, 0}, {14, 26}, {28, 26}, {7, 60}, {14, 34}, {0, 34}}};// .update\_proc of my\_layer:void my\_layer\_update\_proc(Layer \*my\_layer, GContext\* ctx) {// Fill the path:graphics\_context\_set\_fill\_color(ctx, GColorWhite);gpath\_draw\_filled(ctx, s\_my\_path\_ptr);// Stroke the path:graphics\_context\_set\_stroke\_color(ctx, GColorBlack);gpath\_draw\_outline(ctx, s\_my\_path\_ptr);}void setup\_my\_path(void) {s\_my\_path\_ptr = gpath\_create(&BOLT\_PATH\_INFO);// Rotate 15 degrees:gpath\_rotate\_to(s\_my\_path\_ptr, TRIG\_MAX\_ANGLE / 360 \* 15);// Translate by (5, 5):gpath\_move\_to(s\_my\_path\_ptr, GPoint(5, 5));}// For brevity, the setup of my\_layer is not written out...
```

## Function Documentation

[GPath](https://developer.repebble.com/docs/c/Graphics/Drawing_Paths.md#GPath) \* gpath\_create(const [GPathInfo](https://developer.repebble.com/docs/c/Graphics/Drawing_Paths.md#GPathInfo) \* init)

Creates a new [GPath](https://developer.repebble.com/docs/c/Graphics/Drawing_Paths.md#GPath) on the heap based on a series of points described by a [GPathInfo](https://developer.repebble.com/docs/c/Graphics/Drawing_Paths.md#GPathInfo).

Values after initialization:

- `num_points` and `points` pointer: copied from the [GPathInfo](https://developer.repebble.com/docs/c/Graphics/Drawing_Paths.md#GPathInfo).

- `rotation`: 0

- `offset`: (0, 0) 

#### Returns

A pointer to the [GPath](https://developer.repebble.com/docs/c/Graphics/Drawing_Paths.md#GPath). `NULL` if the [GPath](https://developer.repebble.com/docs/c/Graphics/Drawing_Paths.md#GPath) could not be created

void gpath\_destroy([GPath](https://developer.repebble.com/docs/c/Graphics/Drawing_Paths.md#GPath) \* gpath)

Free a dynamically allocated gpath created with [gpath\_create()](https://developer.repebble.com/docs/c/Graphics/Drawing_Paths.md#gpath_create)

void gpath\_draw\_filled(GContext \* ctx, [GPath](https://developer.repebble.com/docs/c/Graphics/Drawing_Paths.md#GPath) \* path)

Draws the fill of a path into a graphics context, using the current fill color, relative to the drawing area as set up by the layering system.

#### Parameters
 ctx

The graphics context to draw into

 path

The path to fill

#### See Also
[graphics\_context\_set\_fill\_color()](https://developer.repebble.com/docs/c/Graphics/Graphics_Context.md#graphics_context_set_fill_color)

void gpath\_draw\_outline(GContext \* ctx, [GPath](https://developer.repebble.com/docs/c/Graphics/Drawing_Paths.md#GPath) \* path)

Draws the outline of a path into a graphics context, using the current stroke color and width, relative to the drawing area as set up by the layering system. The first and last points in the path do have a line between them.

#### Parameters
 ctx

The graphics context to draw into

 path

The path to draw

#### See Also
[graphics\_context\_set\_stroke\_color()](https://developer.repebble.com/docs/c/Graphics/Graphics_Context.md#graphics_context_set_stroke_color)  
[gpath\_draw\_outline\_open()](https://developer.repebble.com/docs/c/Graphics/Drawing_Paths.md#gpath_draw_outline_open)

void gpath\_rotate\_to([GPath](https://developer.repebble.com/docs/c/Graphics/Drawing_Paths.md#GPath) \* path, int32\_t angle)

Sets the absolute rotation of the path. The current rotation will be replaced by the specified angle.

##### Note

Setting a rotation does not affect the points in the path directly. The rotation is applied on-the-fly during drawing, either using [gpath\_draw\_filled()](https://developer.repebble.com/docs/c/Graphics/Drawing_Paths.md#gpath_draw_filled) or [gpath\_draw\_outline()](https://developer.repebble.com/docs/c/Graphics/Drawing_Paths.md#gpath_draw_outline).

#### Parameters
 path

The path onto which to set the rotation

 angle

The absolute angle of the rotation. The angle is represented in the same way that is used with [sin\_lookup()](https://developer.repebble.com/docs/c/Foundation/Math.md#sin_lookup). See [TRIG\_MAX\_ANGLE](https://developer.repebble.com/docs/c/Foundation/Math.md#TRIG_MAX_ANGLE) for more information.

void gpath\_move\_to([GPath](https://developer.repebble.com/docs/c/Graphics/Drawing_Paths.md#GPath) \* path, [GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) point)

Sets the absolute offset of the path. The current translation will be replaced by the specified offset.

##### Note

Setting a translation does not affect the points in the path directly. The translation is applied on-the-fly during drawing, either using [gpath\_draw\_filled()](https://developer.repebble.com/docs/c/Graphics/Drawing_Paths.md#gpath_draw_filled) or [gpath\_draw\_outline()](https://developer.repebble.com/docs/c/Graphics/Drawing_Paths.md#gpath_draw_outline).

#### Parameters
 path

The path onto which to set the translation

 point

The point which is used as the vector for the translation.

void gpath\_draw\_outline\_open(GContext \* ctx, [GPath](https://developer.repebble.com/docs/c/Graphics/Drawing_Paths.md#GPath) \* path)

Draws an open outline of a path into a graphics context, using the current stroke color and width, relative to the drawing area as set up by the layering system. The first and last points in the path do not have a line between them.

#### Parameters
 ctx

The graphics context to draw into

 path

The path to draw

#### See Also
[graphics\_context\_set\_stroke\_color()](https://developer.repebble.com/docs/c/Graphics/Graphics_Context.md#graphics_context_set_stroke_color)  
[gpath\_draw\_outline()](https://developer.repebble.com/docs/c/Graphics/Drawing_Paths.md#gpath_draw_outline)

## Data Structure Documentation

struct GPath

Data structure describing a path, plus its rotation and translation.

##### Note

See the remark with [GPathInfo](https://developer.repebble.com/docs/c/Graphics/Drawing_Paths.md#GPathInfo)

#### Data Fields
[uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) num\_points

The number of points in the `points` array.

[GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) \* points

Pointer to an array of points.

int32\_t rotation

The rotation that will be used when drawing the path with [gpath\_draw\_filled()](https://developer.repebble.com/docs/c/Graphics/Drawing_Paths.md#gpath_draw_filled) or [gpath\_draw\_outline()](https://developer.repebble.com/docs/c/Graphics/Drawing_Paths.md#gpath_draw_outline)

[GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) offset

The translation that will to be used when drawing the path with [gpath\_draw\_filled()](https://developer.repebble.com/docs/c/Graphics/Drawing_Paths.md#gpath_draw_filled) or [gpath\_draw\_outline()](https://developer.repebble.com/docs/c/Graphics/Drawing_Paths.md#gpath_draw_outline)

struct GPathInfo

Data structure describing a naked path.

##### Note

Note that this data structure only refers to an array of points; the points are not stored inside this data structure itself. In most cases, one cannot use a stack-allocated array of GPoints. Instead one often needs to provide longer-lived (static or "global") storage for the points.

#### Data Fields
[uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) num\_points

The number of points in the `points` array.

[GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) \* points

Pointer to an array of points.


---


---

# Drawing Primitives

Source: https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives/

Functions to draw into a graphics context

Use these drawing functions inside a Layer's `.update_proc` drawing callback. A `GContext` is passed into this callback as an argument. This `GContext` can then be used with all of the drawing functions which are documented below. See [Graphics Context](https://developer.repebble.com/docs/c/Graphics/Graphics_Context.md) for more information about the graphics context.

Refer to

[User Interface Layers chapter in the Pebble Developer Guides](https://developer.repebble.com/guides/user-interfaces/layers.md)
 (chapter "Layers") for a conceptual overview of the drawing system, Layers and relevant code examples. 

Other drawing functions and related documentation:

- [Drawing Text](https://developer.repebble.com/docs/c/Graphics/Drawing_Text.md)

- [Drawing Paths](https://developer.repebble.com/docs/c/Graphics/Drawing_Paths.md)

- [Graphics Types](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md) 

## Function Documentation

void graphics\_draw\_pixel(GContext \* ctx, [GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) point)

Draws a pixel at given point in the current stroke color.

#### Parameters
 ctx

The destination graphics context in which to draw

 point

The point at which to draw the pixel

void graphics\_draw\_line(GContext \* ctx, [GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) p0, [GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) p1)

Draws line in the current stroke color, current stroke width and AA flag.

#### Parameters
 ctx

The destination graphics context in which to draw

 p0

The starting point of the line

 p1

The ending point of the line

void graphics\_draw\_rect(GContext \* ctx, [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) rect)

Draws a 1-pixel wide rectangle outline in the current stroke color.

#### Parameters
 ctx

The destination graphics context in which to draw

 rect

The rectangle for which to draw the outline

void graphics\_fill\_rect(GContext \* ctx, [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) rect, [uint16\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint16_t) corner\_radius, [GCornerMask](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md#GCornerMask) corner\_mask)

Fills a rectangle with the current fill color, optionally rounding all or a selection of its corners.

#### Parameters
 ctx

The destination graphics context in which to draw

 rect

The rectangle to fill

 corner\_radius

The rounding radius of the corners in pixels (maximum is 8 pixels)

 corner\_mask

Bitmask of the corners that need to be rounded.

#### See Also
[GCornerMask](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md#GCornerMask)

void graphics\_draw\_circle(GContext \* ctx, [GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) p, [uint16\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint16_t) radius)

Draws the outline of a circle in the current stroke color.

#### Parameters
 ctx

The destination graphics context in which to draw

 p

The center point of the circle

 radius

The radius in pixels

void graphics\_fill\_circle(GContext \* ctx, [GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) p, [uint16\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint16_t) radius)

Fills a circle in the current fill color.

#### Parameters
 ctx

The destination graphics context in which to draw

 p

The center point of the circle

 radius

The radius in pixels

void graphics\_draw\_round\_rect(GContext \* ctx, [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) rect, [uint16\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint16_t) radius)

Draws the outline of a rounded rectangle in the current stroke color.

#### Parameters
 ctx

The destination graphics context in which to draw

 rect

The rectangle defining the dimensions of the rounded rectangle to draw

 radius

The corner radius in pixels

void graphics\_draw\_bitmap\_in\_rect(GContext \* ctx, const GBitmap \* bitmap, [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) rect)

Draws a bitmap into the graphics context, inside the specified rectangle.

##### Note

If the size of `rect` is smaller than the size of the bitmap, the bitmap will be clipped on right and bottom edges. If the size of `rect` is larger than the size of the bitmap, the bitmap will be tiled automatically in both horizontal and vertical directions, effectively drawing a repeating pattern.

#### Parameters
 ctx

The destination graphics context in which to draw the bitmap

 bitmap

The bitmap to draw

 rect

The rectangle in which to draw the bitmap

#### See Also

GBitmap

  

GContext

GBitmap \* graphics\_capture\_frame\_buffer(GContext \* ctx)

A shortcut to capture the framebuffer in the native format of the watch.

#### See Also
[graphics\_capture\_frame\_buffer\_format](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md#graphics_capture_frame_buffer_format)

GBitmap \* graphics\_capture\_frame\_buffer\_format(GContext \* ctx, [GBitmapFormat](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GBitmapFormat) format)

Captures the frame buffer for direct access, using the given format. Graphics functions will not affect the frame buffer while it is captured. The frame buffer is released when `graphics_release_frame_buffer` is called. The frame buffer must be released before the end of a layer's `.update_proc` for the layer to be drawn properly.

While the frame buffer is captured calling `graphics_capture_frame_buffer` will fail and return `NULL`.

##### Note

When writing to the frame buffer, you should respect the visible boundaries of a window on the screen. Use layer\_get\_frame(window\_get\_root\_layer(window)).origin to obtain its position relative to the frame buffer. For example, drawing to (5, 5) in the frame buffer while the window is transitioning to the left with its origin at (-20, 0) would effectively draw that point at (25, 5) relative to the window. For this reason you should consider the window's root layer frame when calculating drawing coordinates.

#### Parameters
 ctx

The graphics context providing the frame buffer

 format

The format in which the framebuffer should be captured. Supported formats are GBitmapFormat1Bit and GBitmapFormat8Bit.

#### Returns

A pointer to the frame buffer. `NULL` if failed.

#### See Also

GBitmap

  
[GBitmapFormat](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GBitmapFormat)  
[layer\_get\_frame](https://developer.repebble.com/docs/c/User_Interface/Layers.md#layer_get_frame)  
[window\_get\_root\_layer](https://developer.repebble.com/docs/c/User_Interface/Window.md#window_get_root_layer)

bool graphics\_release\_frame\_buffer(GContext \* ctx, GBitmap \* buffer)

Releases the frame buffer. Must be called before the end of a layer's `.update_proc` for the layer to be drawn properly.

If `buffer` does not point to the address previously returned by `graphics_capture_frame_buffer` the frame buffer will not be released.

#### Parameters
 ctx

The graphics context providing the frame buffer

 buffer

The pointer to frame buffer

#### Returns

True if the frame buffer was released successfully

bool graphics\_frame\_buffer\_is\_captured(GContext \* ctx)

Whether or not the frame buffer has been captured by `graphics_capture_frame_buffer`. Graphics functions will not affect the frame buffer until it has been released by `graphics_release_frame_buffer`.

#### Parameters
 ctx

The graphics context providing the frame buffer

#### Returns

True if the frame buffer has been captured

void graphics\_draw\_rotated\_bitmap(GContext \* ctx, GBitmap \* src, [GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) src\_ic, int rotation, [GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) dest\_ic)

Draws a rotated bitmap with a memory-sensitive 2x anti-aliasing technique (using ray-finding instead of super-sampling), which is thresholded into a b/w bitmap for 1-bit and color blended for 8-bit.

##### Note

This API has performance limitations that can degrade user experience. Use sparingly.

#### Parameters
 ctx

The destination graphics context in which to draw

 src

The source bitmap to draw

 src\_ic

Instance center (single point unaffected by rotation) relative to source bitmap

 rotation

Angle of rotation. Rotation is an integer between 0 (no rotation) and TRIG\_MAX\_ANGLE (360 degree rotation). Use [DEG\_TO\_TRIGANGLE](https://developer.repebble.com/docs/c/Foundation/Math.md#DEG_TO_TRIGANGLE) to easily convert degrees to the appropriate value.

 dest\_ic

Where to draw the instance center of the rotated bitmap in the context.

void graphics\_draw\_arc(GContext \* ctx, [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) rect, [GOvalScaleMode](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md#GOvalScaleMode) scale\_mode, int32\_t angle\_start, int32\_t angle\_end)

Draws a line arc clockwise between `angle_start` and `angle_end`, where 0° is the top of the circle. If the difference between `angle_start` and `angle_end` is greater than 360°, a full circle will be drawn.

#### Parameters
 ctx

The destination graphics context in which to draw using the current stroke color and antialiasing setting.

 rect

The reference rectangle to derive the center point and radius (see scale\_mode).

 scale\_mode

Determines how rect will be used to derive the center point and radius.

 angle\_start

Radial starting angle. Use [DEG\_TO\_TRIGANGLE](https://developer.repebble.com/docs/c/Foundation/Math.md#DEG_TO_TRIGANGLE) to easily convert degrees to the appropriate value.

 angle\_end

Radial finishing angle. If smaller than `angle_start`, nothing will be drawn.

void graphics\_fill\_radial(GContext \* ctx, [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) rect, [GOvalScaleMode](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md#GOvalScaleMode) scale\_mode, [uint16\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint16_t) inset\_thickness, int32\_t angle\_start, int32\_t angle\_end)

Fills a circle clockwise between `angle_start` and `angle_end`, where 0° is the top of the circle. If the difference between `angle_start` and `angle_end` is greater than 360°, a full circle will be drawn and filled. If `angle_start` is greater than `angle_end` nothing will be drawn.

##### Note

A simple example is drawing a 'Pacman' shape, with a starting angle of -225°, and ending angle of 45°. By setting `inset_thickness` to a non-zero value (such as 30) this example will produce the letter C.

#### Parameters
 ctx

The destination graphics context in which to draw using the current fill color and antialiasing setting.

 rect

The reference rectangle to derive the center point and radius (see scale).

 scale\_mode

Determines how rect will be used to derive the center point and radius.

 inset\_thickness

Describes how thick in pixels the radial will be drawn towards its center measured from the outside.

 angle\_start

Radial starting angle. Use [DEG\_TO\_TRIGANGLE](https://developer.repebble.com/docs/c/Foundation/Math.md#DEG_TO_TRIGANGLE) to easily convert degrees to the appropriate value.

 angle\_end

Radial finishing angle. If smaller than `angle_start`, nothing will be drawn.

[GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) gpoint\_from\_polar([GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) rect, [GOvalScaleMode](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md#GOvalScaleMode) scale\_mode, int32\_t angle)

Calculates a [GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) located at the angle provided on the perimeter of a circle defined by the provided [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect).

#### Parameters
 rect

The reference rectangle to derive the center point and radius (see scale\_mode).

 scale\_mode

Determines how rect will be used to derive the center point and radius.

 angle

The angle at which the point on the circle's perimeter should be calculated. Use [DEG\_TO\_TRIGANGLE](https://developer.repebble.com/docs/c/Foundation/Math.md#DEG_TO_TRIGANGLE) to easily convert degrees to the appropriate value.

#### Returns

The point on the circle's perimeter.

[GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) grect\_centered\_from\_polar([GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) rect, [GOvalScaleMode](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md#GOvalScaleMode) scale\_mode, int32\_t angle, [GSize](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GSize) size)

Calculates a rectangle centered on the perimeter of a circle at a given angle. Use this to construct rectangles that follow the perimeter of a circle as an input for graphics\_fill\_radial\_internal or graphics\_draw\_arc\_internal, e.g. to draw circles every 30 degrees on a watchface.

#### Parameters
 rect

The reference rectangle to derive the circle's center point and radius (see scale\_mode).

 scale\_mode

Determines how rect will be used to derive the circle's center point and radius.

 angle

The angle at which the point on the circle's perimeter should be calculated. Use [DEG\_TO\_TRIGANGLE](https://developer.repebble.com/docs/c/Foundation/Math.md#DEG_TO_TRIGANGLE) to easily convert degrees to the appropriate value.

 size

Width and height of the desired rectangle.

#### Returns

The rectangle centered on the circle's perimeter.

## Enum Documentation

enum GCornerMask

Bit mask values to specify the corners of a rectangle. The values can be combines using binary OR (`|`), For example: the mask to indicate top left and bottom right corners can: be created as follows: `(GCornerTopLeft | GCornerBottomRight)`

#### Enumerators
GCornerNone

No corners.

GCornerTopLeft

Top-Left corner.

GCornerTopRight

Top-Right corner.

GCornerBottomLeft

Bottom-Left corner.

GCornerBottomRight

Bottom-Right corner.

GCornersAll

All corners.

GCornersTop

Top corners.

GCornersBottom

Bottom corners.

GCornersLeft

Left corners.

GCornersRight

Right corners.

enum GOvalScaleMode

Values to specify how a given rectangle should be used to derive an oval shape.

graphics\_fill\_radial\_internal graphics\_draw\_arc\_internal gpoint\_from\_polar\_internal grect\_centered\_from\_polar

#### Enumerators
GOvalScaleModeFitCircle

Places a circle at the center of the rectangle, with a diameter that matches the rectangle's shortest side.

GOvalScaleModeFillCircle

Places a circle at the center of the rectangle, with a diameter that matches the rectangle's longest side. The circle may overflow the bounds of the rectangle.


---


---

# Drawing Text

Source: https://developer.repebble.com/docs/c/Graphics/Drawing_Text/

Functions to draw text into a graphics context

See [Graphics Context](https://developer.repebble.com/docs/c/Graphics/Graphics_Context.md) for more information about the graphics context.

Other drawing functions and related documentation:

- [Drawing Primitives](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md)

- [Drawing Paths](https://developer.repebble.com/docs/c/Graphics/Drawing_Paths.md)

- [Graphics Types](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md) 

## Function Documentation

GTextAttributes \* graphics\_text\_attributes\_create(void)

Creates an instance of GTextAttributes for advanced control when rendering text.

#### Returns

New instance of GTextAttributes

#### See Also
[graphics\_draw\_text](https://developer.repebble.com/docs/c/Graphics/Drawing_Text.md#graphics_draw_text)

void graphics\_text\_attributes\_destroy(GTextAttributes \* text\_attributes)

Destroys a previously created instance of GTextAttributes.

void graphics\_text\_attributes\_restore\_default\_text\_flow(GTextAttributes \* text\_attributes)

Restores text flow to the rectangular default.

#### Parameters
 text\_attributes

The attributes for which to disable text flow

#### See Also
[graphics\_text\_attributes\_enable\_screen\_text\_flow](https://developer.repebble.com/docs/c/Graphics/Drawing_Text.md#graphics_text_attributes_enable_screen_text_flow)  
[text\_layer\_restore\_default\_text\_flow\_and\_paging](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md#text_layer_restore_default_text_flow_and_paging)

void graphics\_text\_attributes\_enable\_screen\_text\_flow(GTextAttributes \* text\_attributes, uint8\_t inset)

Enables text flow that follows the boundaries of the screen.

#### Parameters
 text\_attributes

The attributes for which text flow should be enabled

 inset

Additional amount of pixels to inset to the inside of the screen for text flow calculation. Can be zero.

#### See Also
[graphics\_text\_attributes\_restore\_default\_text\_flow](https://developer.repebble.com/docs/c/Graphics/Drawing_Text.md#graphics_text_attributes_restore_default_text_flow)  
[text\_layer\_enable\_screen\_text\_flow\_and\_paging](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md#text_layer_enable_screen_text_flow_and_paging)

void graphics\_text\_attributes\_restore\_default\_paging(GTextAttributes \* text\_attributes)

Restores paging and locked content origin to the defaults.

#### Parameters
 text\_attributes

The attributes for which to restore paging and locked content origin

#### See Also
[graphics\_text\_attributes\_enable\_paging](https://developer.repebble.com/docs/c/Graphics/Drawing_Text.md#graphics_text_attributes_enable_paging)  
[text\_layer\_restore\_default\_text\_flow\_and\_paging](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md#text_layer_restore_default_text_flow_and_paging)

void graphics\_text\_attributes\_enable\_paging(GTextAttributes \* text\_attributes, [GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) content\_origin\_on\_screen, [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) paging\_on\_screen)

Enables paging and locks the text flow calculation to a fixed point on the screen.

#### Parameters
 text\_attributes

Attributes for which to enable paging and locked content origin

 content\_origin\_on\_screen

Absolute coordinate on the screen where the text content starts before an animation or scrolling takes place. Usually the frame's origin of a layer in screen coordinates.

 paging\_on\_screen

Rectangle in absolute coordinates on the screen that describes where text content pages. Usually the container's absolute frame in screen coordinates.

#### See Also
[graphics\_text\_attributes\_restore\_default\_paging](https://developer.repebble.com/docs/c/Graphics/Drawing_Text.md#graphics_text_attributes_restore_default_paging)  
[graphics\_text\_attributes\_enable\_screen\_text\_flow](https://developer.repebble.com/docs/c/Graphics/Drawing_Text.md#graphics_text_attributes_enable_screen_text_flow)  
[text\_layer\_enable\_screen\_text\_flow\_and\_paging](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md#text_layer_enable_screen_text_flow_and_paging)  
[layer\_convert\_point\_to\_screen](https://developer.repebble.com/docs/c/User_Interface/Layers.md#layer_convert_point_to_screen)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

void graphics\_draw\_text(GContext \* ctx, const char \* text, [GFont](https://developer.repebble.com/docs/c/Graphics/Fonts.md#GFont) const font, const [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) box, const [GTextOverflowMode](https://developer.repebble.com/docs/c/Graphics/Drawing_Text.md#GTextOverflowMode) overflow\_mode, const [GTextAlignment](https://developer.repebble.com/docs/c/Graphics/Drawing_Text.md#GTextAlignment) alignment, GTextAttributes \* text\_attributes)

Draw text into the current graphics context, using the context's current text color. The text will be drawn inside a box with the specified dimensions and configuration, with clipping occuring automatically.

#### Parameters
 ctx

The destination graphics context in which to draw

 text

The zero terminated UTF-8 string to draw

 font

The font in which the text should be set

 box

The bounding box in which to draw the text. The first line of text will be drawn against the top of the box.

 overflow\_mode

The overflow behavior, in case the text is larger than what fits inside the box.

 alignment

The horizontal alignment of the text

 text\_attributes

Optional text attributes to describe the characteristics of the text

void graphics\_draw\_text(GContext \* ctx, const char \* text, [GFont](https://developer.repebble.com/docs/c/Graphics/Fonts.md#GFont) const font, const [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) box, const [GTextOverflowMode](https://developer.repebble.com/docs/c/Graphics/Drawing_Text.md#GTextOverflowMode) overflow\_mode, const [GTextAlignment](https://developer.repebble.com/docs/c/Graphics/Drawing_Text.md#GTextAlignment) alignment, GTextAttributes \* text\_attributes)

Draw text into the current graphics context, using the context's current text color. The text will be drawn inside a box with the specified dimensions and configuration, with clipping occuring automatically.

#### Parameters
 ctx

The destination graphics context in which to draw

 text

The zero terminated UTF-8 string to draw

 font

The font in which the text should be set

 box

The bounding box in which to draw the text. The first line of text will be drawn against the top of the box.

 overflow\_mode

The overflow behavior, in case the text is larger than what fits inside the box.

 alignment

The horizontal alignment of the text

 text\_attributes

Optional text attributes to describe the characteristics of the text

void graphics\_draw\_text(GContext \* ctx, const char \* text, [GFont](https://developer.repebble.com/docs/c/Graphics/Fonts.md#GFont) const font, const [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) box, const [GTextOverflowMode](https://developer.repebble.com/docs/c/Graphics/Drawing_Text.md#GTextOverflowMode) overflow\_mode, const [GTextAlignment](https://developer.repebble.com/docs/c/Graphics/Drawing_Text.md#GTextAlignment) alignment, GTextAttributes \* text\_attributes)

Draw text into the current graphics context, using the context's current text color. The text will be drawn inside a box with the specified dimensions and configuration, with clipping occurring automatically.

#### Parameters
 ctx

The destination graphics context in which to draw

 text

The zero terminated UTF-8 string to draw

 font

The font in which the text should be set

 box

The bounding box in which to draw the text. The first line of text will be drawn against the top of the box.

 overflow\_mode

The overflow behavior, in case the text is larger than what fits inside the box.

 alignment

The horizontal alignment of the text

 text\_attributes

Optional text attributes to describe the characteristics of the text

[GSize](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GSize) graphics\_text\_layout\_get\_content\_size(const char \* text, [GFont](https://developer.repebble.com/docs/c/Graphics/Fonts.md#GFont) const font, const [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) box, const [GTextOverflowMode](https://developer.repebble.com/docs/c/Graphics/Drawing_Text.md#GTextOverflowMode) overflow\_mode, const [GTextAlignment](https://developer.repebble.com/docs/c/Graphics/Drawing_Text.md#GTextAlignment) alignment)

Obtain the maximum size that a text with given font, overflow mode and alignment occupies within a given rectangular constraint.

#### Parameters
 text

The zero terminated UTF-8 string for which to calculate the size

 font

The font in which the text should be set while calculating the size

 box

The bounding box in which the text should be constrained

 overflow\_mode

The overflow behavior, in case the text is larger than what fits inside the box.

 alignment

The horizontal alignment of the text

#### Returns

The maximum size occupied by the text

#### See Also

app\_graphics\_text\_layout\_get\_content\_size\_with\_attributes

[GSize](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GSize) graphics\_text\_layout\_get\_content\_size\_with\_attributes(const char \* text, [GFont](https://developer.repebble.com/docs/c/Graphics/Fonts.md#GFont) const font, const [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) box, const [GTextOverflowMode](https://developer.repebble.com/docs/c/Graphics/Drawing_Text.md#GTextOverflowMode) overflow\_mode, const [GTextAlignment](https://developer.repebble.com/docs/c/Graphics/Drawing_Text.md#GTextAlignment) alignment, GTextAttributes \* text\_attributes)

Obtain the maximum size that a text with given font, overflow mode and alignment occupies within a given rectangular constraint.

#### Parameters
 text

The zero terminated UTF-8 string for which to calculate the size

 font

The font in which the text should be set while calculating the size

 box

The bounding box in which the text should be constrained

 overflow\_mode

The overflow behavior, in case the text is larger than what fits inside the box.

 alignment

The horizontal alignment of the text

 text\_attributes

Optional text attributes to describe the characteristics of the text

#### Returns

The maximum size occupied by the text

#### See Also

app\_graphics\_text\_layout\_get\_content\_size

## Enum Documentation

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

enum GTextOverflowMode

Text overflow mode controls the way text overflows when the string that is drawn does not fit inside the area constraint.

graphics\_draw\_text text\_layer\_set\_overflow\_mode

#### Enumerators
GTextOverflowModeWordWrap

On overflow, wrap words to a new line below the current one. Once vertical space is consumed, the last line may be clipped.

GTextOverflowModeTrailingEllipsis

On overflow, wrap words to a new line below the current one. Once vertical space is consumed, truncate as needed to fit a trailing ellipsis (...). Clipping may occur if the vertical space cannot accomodate the first line of text.

GTextOverflowModeFill

Acts like GTextOverflowModeTrailingEllipsis, plus trims leading and trailing newlines, while treating all other newlines as spaces.

enum GTextOverflowMode

Text overflow mode controls the way text overflows when the string that is drawn does not fit inside the area constraint.

graphics\_draw\_text text\_layer\_set\_overflow\_mode

#### Enumerators
GTextOverflowModeWordWrap

On overflow, wrap words to a new line below the current one. Once vertical space is consumed, the last line may be clipped.

GTextOverflowModeTrailingEllipsis

On overflow, wrap words to a new line below the current one. Once vertical space is consumed, truncate as needed to fit a trailing ellipsis (...). Clipping may occur if the vertical space cannot accomodate the first line of text.

GTextOverflowModeFill

Acts like GTextOverflowModeTrailingEllipsis, plus trims leading and trailing newlines, while treating all other newlines as spaces.

enum GTextOverflowMode

Text overflow mode controls the way text overflows when the string that is drawn does not fit inside the area constraint.

graphics\_draw\_text text\_layer\_set\_overflow\_mode

#### Enumerators
GTextOverflowModeWordWrap

On overflow, wrap words to a new line below the current one. Once vertical space is consumed, the last line may be clipped.

GTextOverflowModeTrailingEllipsis

On overflow, wrap words to a new line below the current one. Once vertical space is consumed, truncate as needed to fit a trailing ellipsis (...). Clipping may occur if the vertical space cannot accommodate the first line of text.

GTextOverflowModeFill

Acts like GTextOverflowModeTrailingEllipsis, plus trims leading and trailing newlines, while treating all other newlines as spaces.

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

enum GTextAlignment

Text aligment controls the way the text is aligned inside the box the text is drawn into.

graphics\_draw\_text text\_layer\_set\_text\_alignment

#### Enumerators
GTextAlignmentLeft

Aligns the text to the left of the drawing box.

GTextAlignmentCenter

Aligns the text centered inside the drawing box.

GTextAlignmentRight

Aligns the text to the right of the drawing box.

enum GTextAlignment

Text aligment controls the way the text is aligned inside the box the text is drawn into.

graphics\_draw\_text text\_layer\_set\_text\_alignment

#### Enumerators
GTextAlignmentLeft

Aligns the text to the left of the drawing box.

GTextAlignmentCenter

Aligns the text centered inside the drawing box.

GTextAlignmentRight

Aligns the text to the right of the drawing box.

enum GTextAlignment

Text alignment controls the way the text is aligned inside the box the text is drawn into.

graphics\_draw\_text text\_layer\_set\_text\_alignment

#### Enumerators
GTextAlignmentLeft

Aligns the text to the left of the drawing box.

GTextAlignmentCenter

Aligns the text centered inside the drawing box.

GTextAlignmentRight

Aligns the text to the right of the drawing box.

## Typedef Documentation

 typedef struct GTextAttributes GTextAttributes


---


---

# Fonts

Source: https://developer.repebble.com/docs/c/Graphics/Fonts/

Custom and system fonts.

Pebble OS provides you with a wide range of system fonts that you can use when you need to display and render text or numbers in your Pebble watchface or watchapp.

If you want to use a system font, you call [fonts\_get\_system\_font()](https://developer.repebble.com/docs/c/Graphics/Fonts.md#fonts_get_system_font) and simply pass it the name of the system font you want.

To use a custom font, call [fonts\_load\_custom\_font()](https://developer.repebble.com/docs/c/Graphics/Fonts.md#fonts_load_custom_font). The sample code feature\_custom\_font shows how you can do this programmatically, using a font resource to convert a TrueType font into a rasterized version of that font at a specified font size.

For example:

```
GFont custom\_font = fonts\_load\_custom\_font(resource\_get\_handle(RESOURCE\_ID\_FONT\_OSP\_DIN\_44));
```

Raster Gothic Condensed is the font used throughout the Pebble system, largely because it is optimized for monochromatic displays. Pebble selected this font because it allows a relatively large number of characters to be displayed on a single line, also because the font has an excellent readability vs. size ratio.

Refer to the chapter

[App Resources in the Pebble Developer Guides](https://developer.repebble.com/guides/pebble-apps/resources/)
 which explains how to work with font resources and embed a font into your app. 

## Function Documentation

[GFont](https://developer.repebble.com/docs/c/Graphics/Fonts.md#GFont) fonts\_get\_system\_font(const char \* font\_key)

Loads a system font corresponding to the specified font key.

##### Note

This may load a font from the flash peripheral into RAM.

#### Parameters
 font\_key

The string key of the font to load. See [System Fonts](https://developer.repebble.com/guides/app-resources/system-fonts.md) guide for a list of system fonts.

#### Returns

An opaque pointer to the loaded font, or, a pointer to the default (fallback) font if the specified font cannot be loaded.

[GFont](https://developer.repebble.com/docs/c/Graphics/Fonts.md#GFont) fonts\_load\_custom\_font([ResHandle](https://developer.repebble.com/docs/c/Foundation/Resources.md#ResHandle) handle)

Loads a custom font.

##### Note

this may load a font from the flash peripheral into RAM.

#### Parameters
 handle

The resource handle of the font to load. See resource\_ids.auto.h for a list of resource IDs, and use `resource_get_handle()` to obtain the resource handle.

#### Returns

An opaque pointer to the loaded font, or a pointer to the default (fallback) font if the specified font cannot be loaded.

#### See Also

Read the [App Resources](https://developer.repebble.com/guides/pebble-apps/resources/) guide on how to embed a font into your app.

void fonts\_unload\_custom\_font([GFont](https://developer.repebble.com/docs/c/Graphics/Fonts.md#GFont) font)

Unloads the specified custom font and frees the memory that is occupied by it.

##### Note

When an application exits, the system automatically unloads all fonts that have been loaded.

#### Parameters
 font

The font to unload.

## Typedef Documentation

 typedef struct FontInfo FontInfo

 typedef FontInfo \* GFont

Pointer to opaque font data structure.

#### See Also
[fonts\_load\_custom\_font()](https://developer.repebble.com/docs/c/Graphics/Fonts.md#fonts_load_custom_font)  
[text\_layer\_set\_font()](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md#text_layer_set_font)  
[graphics\_draw\_text()](https://developer.repebble.com/docs/c/Graphics/Drawing_Text.md#graphics_draw_text)


---


---

# Graphics

Source: https://developer.repebble.com/docs/c/Graphics/

Low-level drawing routines.

The Graphics framework defines a set of APIs that can be used to draw paths, primitives and text, as well as handle the loading of fonts and the setting of graphics contexts for compositing, fill color and text color.

## Modules

#### [Draw Commands](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md)

Pebble Draw Commands are a way to encode arbitrary path draw and fill calls in binary format, so that vector-like graphics can be represented on the watch.

#### [Drawing Paths](https://developer.repebble.com/docs/c/Graphics/Drawing_Paths.md)

Functions to draw polygons into a graphics context

#### [Drawing Primitives](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md)

Functions to draw into a graphics context

#### [Drawing Text](https://developer.repebble.com/docs/c/Graphics/Drawing_Text.md)

Functions to draw text into a graphics context

#### [Fonts](https://developer.repebble.com/docs/c/Graphics/Fonts.md)

Custom and system fonts.

#### [Graphics Context](https://developer.repebble.com/docs/c/Graphics/Graphics_Context.md)

The "canvas" into which an application draws

#### [Graphics Types](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md)

Basic graphics types (point, rect, size, color, bitmaps, etc.) and utility functions.


---


---

# Graphics Context

Source: https://developer.repebble.com/docs/c/Graphics/Graphics_Context/

The "canvas" into which an application draws

The Pebble OS graphics engine, inspired by several notable graphics systems, including Apple’s Quartz 2D and its predecessor QuickDraw, provides your app with a canvas into which to draw, namely, the graphics context. A graphics context is the target into which graphics functions can paint, using Pebble drawing routines (see [Drawing Primitives](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md), [Drawing Paths](https://developer.repebble.com/docs/c/Graphics/Drawing_Paths.md) and [Drawing Text](https://developer.repebble.com/docs/c/Graphics/Drawing_Text.md)).

A graphics context holds a reference to the bitmap into which to paint. It also holds the current drawing state, like the current fill color, stroke color, clipping box, drawing box, compositing mode, and so on. The GContext struct is the type representing the graphics context.

For drawing in your Pebble watchface or watchapp, you won't need to create a GContext yourself. In most cases, it is provided by Pebble OS as an argument passed into a render callback (the .update\_proc of a Layer).

Your app can’t call drawing functions at any given point in time: Pebble OS will request your app to render. Typically, your app will be calling out to graphics functions in the .update\_proc callback of a Layer.

## Function Documentation

void graphics\_context\_set\_stroke\_color(GContext \* ctx, GColor color)

Sets the current stroke color of the graphics context.

#### Parameters
 ctx

The graphics context onto which to set the stroke color

 color

The new stroke color

void graphics\_context\_set\_fill\_color(GContext \* ctx, GColor color)

Sets the current fill color of the graphics context.

#### Parameters
 ctx

The graphics context onto which to set the fill color

 color

The new fill color

void graphics\_context\_set\_text\_color(GContext \* ctx, GColor color)

Sets the current text color of the graphics context.

#### Parameters
 ctx

The graphics context onto which to set the text color

 color

The new text color

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

void graphics\_context\_set\_compositing\_mode(GContext \* ctx, [GCompOp](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GCompOp) mode)

Sets the current bitmap compositing mode of the graphics context.

##### Note

At the moment, this only affects the bitmaps drawing operations - [graphics\_draw\_bitmap\_in\_rect()](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md#graphics_draw_bitmap_in_rect), [graphics\_draw\_rotated\_bitmap](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md#graphics_draw_rotated_bitmap), and anything that uses those APIs -, but it currently does not affect the filling or stroking operations.

#### Parameters
 ctx

The graphics context onto which to set the compositing mode

 mode

The new compositing mode

#### See Also
[GCompOp](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GCompOp)  
[bitmap\_layer\_set\_compositing\_mode()](https://developer.repebble.com/docs/c/User_Interface/Layers/BitmapLayer.md#bitmap_layer_set_compositing_mode)

void graphics\_context\_set\_compositing\_mode(GContext \* ctx, [GCompOp](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GCompOp) mode)

Sets the current bitmap compositing mode of the graphics context.

##### Note

At the moment, this only affects the bitmaps drawing operations - [graphics\_draw\_bitmap\_in\_rect()](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md#graphics_draw_bitmap_in_rect), [graphics\_draw\_rotated\_bitmap](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md#graphics_draw_rotated_bitmap), and anything that uses those APIs -, but it currently does not affect the filling or stroking operations.

#### Parameters
 ctx

The graphics context onto which to set the compositing mode

 mode

The new compositing mode

#### See Also
[GCompOp](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GCompOp)  
[bitmap\_layer\_set\_compositing\_mode()](https://developer.repebble.com/docs/c/User_Interface/Layers/BitmapLayer.md#bitmap_layer_set_compositing_mode)

void graphics\_context\_set\_compositing\_mode(GContext \* ctx, [GCompOp](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GCompOp) mode)

Sets the current bitmap compositing mode of the graphics context. The default mode is GCompOpAssign i.e. bitmap transparency disabled.

##### Note

At the moment, this only affects the bitmaps drawing operations - [graphics\_draw\_bitmap\_in\_rect()](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md#graphics_draw_bitmap_in_rect), [graphics\_draw\_rotated\_bitmap](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md#graphics_draw_rotated_bitmap), and anything that uses those APIs -, but it currently does not affect the filling or stroking operations.

#### Parameters
 ctx

The graphics context onto which to set the compositing mode

 mode

The new compositing mode

#### See Also
[GCompOp](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GCompOp)  
[bitmap\_layer\_set\_compositing\_mode()](https://developer.repebble.com/docs/c/User_Interface/Layers/BitmapLayer.md#bitmap_layer_set_compositing_mode)

void graphics\_context\_set\_antialiased(GContext \* ctx, bool enable)

Sets whether antialiasing is applied to stroke drawing.

##### Note

Default value is true.

#### Parameters
 ctx

The graphics context onto which to set the antialiasing

 enable

True = antialiasing enabled, False = antialiasing disabled

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

void graphics\_context\_set\_stroke\_width(GContext \* ctx, uint8\_t stroke\_width)

Sets the width of the stroke for drawing routines.

##### Note

If stroke width of zero is passed, it will be ignored and will not change the value stored in GContext. Currently, only odd stroke\_width values are supported. If an even value is passed in, the value will be stored as is, but the drawing routines will round down to the previous integral value when drawing. Default value is 1.

#### Parameters
 ctx

The graphics context onto which to set the stroke width

 stroke\_width

Width in pixels of the stroke.

void graphics\_context\_set\_stroke\_width(GContext \* ctx, uint8\_t stroke\_width)

Sets the width of the stroke for drawing routines.

##### Note

If stroke width of zero is passed, it will be ignored and will not change the value stored in GContext. Currently, only odd stroke\_width values are supported. If an even value is passed in, the value will be stored as is, but the drawing routines will round down to the previous integral value when drawing. Default value is 1.

#### Parameters
 ctx

The graphics context onto which to set the stroke width

 stroke\_width

Width in pixels of the stroke.

void graphics\_context\_set\_stroke\_width(GContext \* ctx, uint8\_t stroke\_width)

Sets the width of the stroke for drawing routines.

##### Note

If stroke width of zero is passed, it will be ignored and will not change the value stored in GContext. Currently, only odd stroke\_width values are supported. If an even value is passed in, the value will be stored as is, but line and circle drawing (including [GPath](https://developer.repebble.com/docs/c/Graphics/Drawing_Paths.md#GPath) outlines) rounds it up to the next odd value when drawing. [graphics\_draw\_rect()](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md#graphics_draw_rect) draws a stroke width of 2 as 1, and [graphics\_draw\_arc()](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md#graphics_draw_arc) uses the width as given. Default value is 1.

#### Parameters
 ctx

The graphics context onto which to set the stroke width

 stroke\_width

Width in pixels of the stroke.


---


---

# Graphics Types

Source: https://developer.repebble.com/docs/c/Graphics/Graphics_Types/

Basic graphics types (point, rect, size, color, bitmaps, etc.) and utility functions.

## Modules

#### [Color Definitions](https://developer.repebble.com/docs/c/Graphics/Graphics_Types/Color_Definitions.md)

A list of all of the named colors available with links to the color map on the Pebble Developer website.

## Function Documentation

bool gcolor\_equal(GColor8 x, GColor8 y)

True if both colors are identical or both are invisible (i.e. both have alpha values of .a=0).

GColor8 gcolor\_legible\_over(GColor8 background\_color)

This method assists in improving the legibility of text on various background colors. It takes the background color for the region in question and computes a color for maximum legibility.

#### Parameters
 background\_color

Background color for the region in question

#### Returns

A legible color for the given background color

bool gpoint\_equal(const [GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) \*const point\_a, const [GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) \*const point\_b)

Tests whether 2 points are equal.

#### Parameters
 point\_a

Pointer to the first point

 point\_b

Pointer to the second point

#### Returns

`true` if both points are equal, `false` if not.

bool gsize\_equal(const [GSize](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GSize) \* size\_a, const [GSize](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GSize) \* size\_b)

Tests whether 2 sizes are equal.

#### Parameters
 size\_a

Pointer to the first size

 size\_b

Pointer to the second size

#### Returns

`true` if both sizes are equal, `false` if not.

bool grect\_equal(const [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) \*const rect\_a, const [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) \*const rect\_b)

Tests whether 2 rectangles are equal.

#### Parameters
 rect\_a

Pointer to the first rectangle

 rect\_b

Pointer to the second rectangle

#### Returns

`true` if both rectangles are equal, `false` if not.

bool grect\_is\_empty(const [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) \*const rect)

Tests whether the size of the rectangle is (0, 0).

##### Note

If the width and/or height of a rectangle is negative, this function will return `true`!

#### Parameters
 rect

Pointer to the rectangle

#### Returns

`true` if the rectangle its size is (0, 0), or `false` if not.

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

void grect\_standardize([GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) \* rect)

Converts a rectangle's values so that the components of its size (width and/or height) are both positive. In the width and/or height are negative, the origin will offset, so that the final rectangle overlaps with the original. For example, a [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) with size (-10, -5) and origin (20, 20), will be standardized to size (10, 5) and origin (10, 15).

#### Parameters
 rect (in)

The rectangle to convert.

 rect (out)

The standardized rectangle.

void grect\_standardize([GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) \* rect)

Converts a rectangle's values so that the components of its size (width and/or height) are both positive. In the width and/or height are negative, the origin will offset, so that the final rectangle overlaps with the original. For example, a [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) with size (-10, -5) and origin (20, 20), will be standardized to size (10, 5) and origin (10, 15).

#### Parameters
 rect (in)

The rectangle to convert.

 rect (out)

The standardized rectangle.

void grect\_standardize([GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) \* rect)

Converts a rectangle's values so that the components of its size (width and/or height) are both positive. In the width and/or height are negative, the origin will offset, so that the final rectangle overlaps with the original. For example, a [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) with size (-10, -5) and origin (20, 20), will be standardized to size (10, 5) and origin (10, 15).

#### Parameters
 rect (inout)

The rectangle to convert, set to the standardized rectangle.

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

void grect\_clip([GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) \*const rect\_to\_clip, const [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) \*const rect\_clipper)

Trim one rectangle using the edges of a second rectangle.

#### Parameters
 rect\_to\_clip (in)

The rectangle that needs to be clipped (in place).

 rect\_to\_clip (out)

The clipped rectangle.

 rect\_clipper

The rectangle of which the edges will serve as "scissors" in order to trim `rect_to_clip`.

void grect\_clip([GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) \*const rect\_to\_clip, const [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) \*const rect\_clipper)

Trim one rectangle using the edges of a second rectangle.

#### Parameters
 rect\_to\_clip (in)

The rectangle that needs to be clipped (in place).

 rect\_to\_clip (out)

The clipped rectangle.

 rect\_clipper

The rectangle of which the edges will serve as "scissors" in order to trim `rect_to_clip`.

void grect\_clip([GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) \*const rect\_to\_clip, const [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) \*const rect\_clipper)

Trim one rectangle using the edges of a second rectangle.

#### Parameters
 rect\_to\_clip (inout)

The rectangle that needs to be clipped (in place).

 rect\_clipper

The rectangle of which the edges will serve as "scissors" in order to trim `rect_to_clip`.

bool grect\_contains\_point(const [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) \* rect, const [GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) \* point)

Tests whether a rectangle contains a point.

#### Parameters
 rect

The rectangle

 point

The point

#### Returns

`true` if the rectangle contains the point, or `false` if it does not.

[GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) grect\_center\_point(const [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) \* rect)

Convenience function to compute the center-point of a given rectangle. This is equal to `(rect->x + rect->width / 2, rect->y + rect->height / 2)`.

#### Parameters
 rect

The rectangle for which to calculate the center point.

#### Returns

The point at the center of `rect`

[GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) grect\_crop([GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) rect, const int32\_t crop\_size\_px)

Reduce the width and height of a rectangle by insetting each of the edges with a fixed inset. The returned rectangle will be centered relative to the input rectangle.

##### Note

The function will trip an assertion if the crop yields a rectangle with negative width or height.

#### Parameters
 rect

The rectangle that will be inset

 crop\_size\_px

The inset by which each of the rectangle will be inset. A positive inset value results in a smaller rectangle, while negative inset value results in a larger rectangle.

#### Returns

The cropped rectangle.

[uint16\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint16_t) gbitmap\_get\_bytes\_per\_row(const GBitmap \* bitmap)

Get the number of bytes per row in the bitmap data for the given GBitmap. On rectangular displays, this can be used as a safe way of iterating over the rows in the bitmap, since bytes per row should be set according to format. On circular displays with pixel format of GBitmapFormat8BitCircular this will return 0, and should not be used for iteration over frame buffer pixels. Instead, use [GBitmapDataRowInfo](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GBitmapDataRowInfo), which provides safe minimum and maximum x values for a given row's y value.

#### Parameters
 bitmap

A pointer to the GBitmap to get the bytes per row

#### Returns

The number of bytes per row of the GBitmap

#### See Also
[gbitmap\_get\_data](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#gbitmap_get_data)

[GBitmapFormat](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GBitmapFormat) gbitmap\_get\_format(const GBitmap \* bitmap)

Get the [GBitmapFormat](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GBitmapFormat) for the GBitmap.

#### Parameters
 bitmap

A pointer to the GBitmap to get the format

#### Returns

The format of the given GBitmap.

uint8\_t \* gbitmap\_get\_data(const GBitmap \* bitmap)

Get a pointer to the raw image data section of the given GBitmap as specified by the format of the bitmap.

#### Parameters
 bitmap

A pointer to the GBitmap to get the data

#### Returns

pointer to the raw image data for the GBitmap

#### See Also
[gbitmap\_get\_bytes\_per\_row](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#gbitmap_get_bytes_per_row)  

GBitmap

void gbitmap\_set\_data(GBitmap \* bitmap, uint8\_t \* data, [GBitmapFormat](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GBitmapFormat) format, [uint16\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint16_t) row\_size\_bytes, bool free\_on\_destroy)

Set the bitmap data for the given GBitmap.

#### Parameters
 bitmap

A pointer to the GBitmap to set data to

 data

A pointer to the bitmap data

 format

the format of the bitmap data. If this is a palettized format, make sure that there is an accompanying call to [gbitmap\_set\_palette](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#gbitmap_set_palette).

 row\_size\_bytes

How many bytes a single row takes. For example, bitmap data of format GBitmapFormat1Bit must have a row size as a multiple of 4 bytes.

 free\_on\_destroy

Set whether the data should be freed when the GBitmap is destroyed.

#### See Also
[gbitmap\_destroy](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#gbitmap_destroy)

[GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) gbitmap\_get\_bounds(const GBitmap \* bitmap)

Gets the bounds of the content for the GBitmap. This is set when loading the image or if changed by [gbitmap\_set\_bounds](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#gbitmap_set_bounds).

#### Parameters
 bitmap

A pointer to the GBitmap to get the bounding box from.

#### Returns

The bounding box for the GBitmap.

#### See Also
[gbitmap\_set\_bounds](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#gbitmap_set_bounds)

void gbitmap\_set\_bounds(GBitmap \* bitmap, [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) bounds)

Set the bounds of the given GBitmap.

#### Parameters
 bitmap

A pointer to the GBitmap to set the bounding box.

 bounds

The bounding box to set.

#### See Also
[gbitmap\_get\_bounds](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#gbitmap_get_bounds)

GColor \* gbitmap\_get\_palette(const GBitmap \* bitmap)

Get the palette for the given GBitmap.

#### Parameters
 bitmap

A pointer to the GBitmap to get the palette from.

#### Returns

Pointer to a GColor array containing the palette colors.

#### See Also
[gbitmap\_set\_palette](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#gbitmap_set_palette)

void gbitmap\_set\_palette(GBitmap \* bitmap, GColor \* palette, bool free\_on\_destroy)

Set the palette for the given GBitmap.

#### Parameters
 bitmap

A pointer to the GBitmap to set the palette to

 palette

The palette to be used. Make sure that the palette is large enough for the bitmap's format.

 free\_on\_destroy

Set whether the palette data should be freed when the GBitmap is destroyed or when another palette is set.

#### See Also
[gbitmap\_get\_format](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#gbitmap_get_format)  
[gbitmap\_destroy](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#gbitmap_destroy)  
[gbitmap\_set\_palette](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#gbitmap_set_palette)

GBitmap \* gbitmap\_create\_with\_resource([uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) resource\_id)

Creates a new GBitmap on the heap using a Pebble image file stored as a resource. The resulting GBitmap must be destroyed using [gbitmap\_destroy()](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#gbitmap_destroy).

#### Parameters
 resource\_id

The ID of the bitmap resource to load

#### Returns

A pointer to the GBitmap. `NULL` if the GBitmap could not be created

GBitmap \* gbitmap\_create\_with\_data(const uint8\_t \* data)

Creates a new GBitmap on the heap initialized with the provided Pebble image data.

The resulting GBitmap must be destroyed using [gbitmap\_destroy()](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#gbitmap_destroy) but the image data will not be freed automatically. The developer is responsible for keeping the image data in memory as long as the bitmap is used and releasing it after the bitmap is destroyed.

##### Note

One way to generate Pebble image data is to use bitmapgen.py in the Pebble SDK to generate a .pbi file.

#### Parameters
 data

The Pebble image data. Must not be NULL. The function assumes the data to be correct; there are no sanity checks performed on the data. The data will not be copied and the pointer must remain valid for the lifetime of this GBitmap.

#### Returns

A pointer to the GBitmap. `NULL` if the GBitmap could not be created

GBitmap \* gbitmap\_create\_as\_sub\_bitmap(const GBitmap \* base\_bitmap, [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) sub\_rect)

Create a new GBitmap on the heap as a sub-bitmap of a 'base' GBitmap, using a [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) to indicate what portion of the base to use. The sub-bitmap will just reference the image data and palette of the base bitmap. No deep-copying occurs as a result of calling this function, thus the caller is responsible for making sure the base bitmap and palette will remain available when using the sub-bitmap. Note that you should not destroy the parent bitmap until the sub\_bitmap has been destroyed. The resulting GBitmap must be destroyed using [gbitmap\_destroy()](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#gbitmap_destroy).

#### Parameters
 base\_bitmap (in)

The bitmap that the sub-bitmap of which the image data will be used by the sub-bitmap

 sub\_rect

The rectangle within the image data of the base bitmap. The bounds of the base bitmap will be used to clip `sub_rect`.

#### Returns

A pointer to the GBitmap. `NULL` if the GBitmap could not be created

GBitmap \* gbitmap\_create\_from\_png\_data(const uint8\_t \* png\_data, [size\_t](https://developer.repebble.com/docs/c/Standard_C/Memory.md#size_t) png\_data\_size)

Create a GBitmap based on raw PNG data. The resulting GBitmap must be destroyed using [gbitmap\_destroy()](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#gbitmap_destroy). The developer is responsible for freeing png\_data following this call.

##### Note

PNG decoding currently supports 1,2,4 and 8 bit palettized and grayscale images.

#### Parameters
 png\_data

PNG image data.

 png\_data\_size

PNG image size in bytes.

#### Returns

A pointer to the GBitmap. `NULL` if the GBitmap could not be created

GBitmap \* gbitmap\_create\_blank([GSize](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GSize) size, [GBitmapFormat](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GBitmapFormat) format)

Creates a new blank GBitmap on the heap initialized to zeroes. In the case that the format indicates a palettized bitmap, a palette of appropriate size will also be allocated on the heap. The resulting GBitmap must be destroyed using [gbitmap\_destroy()](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#gbitmap_destroy).

#### Parameters
 size

The Pebble image dimensions as a [GSize](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GSize).

 format

The [GBitmapFormat](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GBitmapFormat) the created image should be in.

#### Returns

A pointer to the GBitmap. `NULL` if the GBitmap could not be created

GBitmap \* gbitmap\_create\_blank\_with\_palette([GSize](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GSize) size, [GBitmapFormat](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GBitmapFormat) format, GColor \* palette, bool free\_on\_destroy)

Creates a new blank GBitmap on the heap, initialized to zeroes, and assigns it the given palette. No deep-copying of the palette occurs, so the caller is responsible for making sure the palette remains available when using the resulting bitmap. Management of that memory can be handed off to the system with the free\_on\_destroy argument.

#### Parameters
 size

The Pebble image dimensions as a [GSize](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GSize).

 format

the [GBitmapFormat](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GBitmapFormat) the created image and palette should be in.

 palette

a pointer to a palette that is to be used for this GBitmap. The palette should be large enough to hold enough colors for the specified format. For example, GBitmapFormat2BitPalette should have 4 colors, since 2^2 = 4.

 free\_on\_destroy

Set whether the palette data should be freed along with the bitmap data when the GBitmap is destroyed.

#### Returns

A Pointer to the GBitmap. `NULL` if the GBitmap could not be created.

GBitmap \* gbitmap\_create\_palettized\_from\_1bit(const GBitmap \* src\_bitmap)

Given a 1-bit GBitmap, create a new bitmap of format GBitmapFormat1BitPalette. The new data buffer is allocated on the heap, and a 2-color palette is allocated as well.

##### Note

The new bitmap does not depend on any data from src\_bitmap, so src\_bitmap can be freed without worry.

#### Parameters
 src\_bitmap

A GBitmap of format GBitmapFormat1Bit which is to be copied into a newly created GBitmap of format GBitmapFormat1BitPalettized.

#### Returns

The newly created 1-bit palettized GBitmap, or NULL if there is not sufficient space.

void gbitmap\_destroy(GBitmap \* bitmap)

Destroy a GBitmap. This must be called for every bitmap that's been created with gbitmap\_create\_\*.

This function will also free the memory of the bitmap data (bitmap-\>addr) if the bitmap was created with [gbitmap\_create\_blank()](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#gbitmap_create_blank) or [gbitmap\_create\_with\_resource()](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#gbitmap_create_with_resource).

If the GBitmap was created with [gbitmap\_create\_with\_data()](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#gbitmap_create_with_data), you must release the memory after calling [gbitmap\_destroy()](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#gbitmap_destroy).

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

GBitmapSequence \* gbitmap\_sequence\_create\_with\_resource([uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) resource\_id)

Creates a GBitmapSequence from the specified resource (APNG/PNG files)

#### Parameters
 resource\_id

Resource to load and create GBitmapSequence from.

#### Returns

GBitmapSequence pointer if the resource was loaded, NULL otherwise

GBitmapSequence \* gbitmap\_sequence\_create\_with\_resource([uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) resource\_id)

Creates a GBitmapSequence from the specified resource (APNG/PNG files)

#### Parameters
 resource\_id

Resource to load and create GBitmapSequence from.

#### Returns

GBitmapSequence pointer if the resource was loaded, NULL otherwise

GBitmapSequence \* gbitmap\_sequence\_create\_with\_resource([uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) resource\_id)

Creates a GBitmapSequence from the specified resource (APNG/PNG files)

##### Note

APNG frames using the dispose operation APNG\_DISPOSE\_OP\_PREVIOUS are not supported and are treated as APNG\_DISPOSE\_OP\_NONE, so encode animations without it.

#### Parameters
 resource\_id

Resource to load and create GBitmapSequence from.

#### Returns

GBitmapSequence pointer if the resource was loaded, NULL otherwise

bool gbitmap\_sequence\_update\_bitmap\_next\_frame(GBitmapSequence \* bitmap\_sequence, GBitmap \* bitmap, [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) \* delay\_ms)

Updates the contents of the bitmap sequence to the next frame and optionally returns the delay in milliseconds until the next frame.

##### Note

GBitmap must be large enough to accommodate the bitmap\_sequence image [gbitmap\_sequence\_get\_bitmap\_size](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#gbitmap_sequence_get_bitmap_size)

#### Parameters
 bitmap\_sequence

Pointer to loaded bitmap sequence

 bitmap

Pointer to the initialized GBitmap in which to render the bitmap sequence

 delay\_ms (out)

If not NULL, returns the delay in milliseconds until the next frame.

#### Returns

True if frame was rendered. False if all frames (and loops) have been rendered for the sequence. Will also return false if frame could not be rendered (includes out of memory errors).

bool gbitmap\_sequence\_update\_bitmap\_by\_elapsed(GBitmapSequence \* bitmap\_sequence, GBitmap \* bitmap, [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) elapsed\_ms)

Updates the contents of the bitmap sequence to the frame at elapsed in the sequence. For looping animations this accounts for the loop, for example an animation of 1 second that is configured to loop 2 times updated to 1500 ms elapsed time will display the sequence frame at 500 ms. Elapsed time is the time from the start of the animation, and will be ignored if it is for a time earlier than the last rendered frame.

##### Notes

GBitmap must be large enough to accommodate the bitmap\_sequence image [gbitmap\_sequence\_get\_bitmap\_size](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#gbitmap_sequence_get_bitmap_size)

This function is disabled for play\_count 0

#### Parameters
 bitmap\_sequence

Pointer to loaded bitmap sequence

 bitmap

Pointer to the initialized GBitmap in which to render the bitmap sequence

 elapsed\_ms

Elapsed time in milliseconds in the sequence relative to start

#### Returns

True if a frame was rendered. False if all frames (and loops) have already been rendered for the sequence. Will also return false if frame could not be rendered (includes out of memory errors).

void gbitmap\_sequence\_destroy(GBitmapSequence \* bitmap\_sequence)

Deletes the GBitmapSequence structure and frees any allocated memory/decoder\_data.

#### Parameters
 bitmap\_sequence

Pointer to the bitmap sequence to free (delete)

bool gbitmap\_sequence\_restart(GBitmapSequence \* bitmap\_sequence)

Restarts the GBitmapSequence to the first frame [gbitmap\_sequence\_update\_bitmap\_next\_frame](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#gbitmap_sequence_update_bitmap_next_frame).

#### Parameters
 bitmap\_sequence

Pointer to loaded bitmap sequence

#### Returns

True if sequence was restarted, false otherwise

int32\_t gbitmap\_sequence\_get\_current\_frame\_idx(GBitmapSequence \* bitmap\_sequence)

This function gets the current frame number for the bitmap sequence.

#### Parameters
 bitmap\_sequence

Pointer to loaded bitmap sequence

#### Returns

index of current frame in the current loop of the bitmap sequence

[uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) gbitmap\_sequence\_get\_total\_num\_frames(GBitmapSequence \* bitmap\_sequence)

This function sets the total number of frames for the bitmap sequence.

#### Parameters
 bitmap\_sequence

Pointer to loaded bitmap sequence

#### Returns

number of frames contained in a single loop of the bitmap sequence

[uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) gbitmap\_sequence\_get\_play\_count(GBitmapSequence \* bitmap\_sequence)

This function gets the play count (number of times to repeat) the bitmap sequence.

##### Note

This value is initialized by the bitmap sequence data, and is modified by [gbitmap\_sequence\_set\_play\_count](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#gbitmap_sequence_set_play_count)

#### Parameters
 bitmap\_sequence

Pointer to loaded bitmap sequence

#### Returns

Play count of bitmap sequence, PLAY\_COUNT\_INFINITE for infinite looping

void gbitmap\_sequence\_set\_play\_count(GBitmapSequence \* bitmap\_sequence, [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) play\_count)

This function sets the play count (number of times to repeat) the bitmap sequence.

#### Parameters
 bitmap\_sequence

Pointer to loaded bitmap sequence

 play\_count

Number of times to repeat the bitmap sequence with 0 disabling update\_by\_elapsed and update\_next\_frame, and PLAY\_COUNT\_INFINITE for infinite looping of the animation

[GSize](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GSize) gbitmap\_sequence\_get\_bitmap\_size(GBitmapSequence \* bitmap\_sequence)

This function gets the minimum required size (dimensions) necessary to render the bitmap sequence to a GBitmap using the /ref gbitmap\_sequence\_update\_bitmap\_next\_frame.

#### Parameters
 bitmap\_sequence

Pointer to loaded bitmap sequence

#### Returns

Dimensions required to render the bitmap sequence to a GBitmap

[GBitmapDataRowInfo](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GBitmapDataRowInfo) gbitmap\_get\_data\_row\_info(const GBitmap \* bitmap, [uint16\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint16_t) y)

Provides information about a pixel data row.

##### Note

This function does not respect the bitmap's bounds but purely operates on the pixel data. This function works with every bitmap format including GBitmapFormat1Bit. The result of the function for invalid rows is undefined.

#### Parameters
 bitmap

A pointer to the GBitmap to get row info

 y

Absolute row number in the pixel data, independent from the bitmap's bounds

#### Returns

Description of the row

#### See Also
[gbitmap\_get\_data](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#gbitmap_get_data)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

void grect\_align([GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) \* rect, const [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) \* inside\_rect, const [GAlign](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GAlign) alignment, const bool clip)

Aligns one rectangle within another rectangle, using an alignment parameter. The relative coordinate systems of both rectangles are assumed to be the same. When clip is true, `rect` is also clipped by the constraint.

#### Parameters
 rect (in)

The rectangle to align (in place)

 rect (out)

The aligned and optionally clipped rectangle

 inside\_rect

The rectangle in which to align `rect`

 alignment

Determines the alignment of `rect` within `inside_rect` by specifying what edges of should overlap.

 clip

Determines whether `rect` should be trimmed using the edges of `inside_rect` in case `rect` extends outside of the area that `inside_rect` covers after the alignment.

void grect\_align([GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) \* rect, const [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) \* inside\_rect, const [GAlign](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GAlign) alignment, const bool clip)

Aligns one rectangle within another rectangle, using an alignment parameter. The relative coordinate systems of both rectangles are assumed to be the same. When clip is true, `rect` is also clipped by the constraint.

#### Parameters
 rect (in)

The rectangle to align (in place)

 rect (out)

The aligned and optionally clipped rectangle

 inside\_rect

The rectangle in which to align `rect`

 alignment

Determines the alignment of `rect` within `inside_rect` by specifying what edges of should overlap.

 clip

Determines whether `rect` should be trimmed using the edges of `inside_rect` in case `rect` extends outside of the area that `inside_rect` covers after the alignment.

void grect\_align([GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) \* rect, const [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) \* inside\_rect, const [GAlign](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GAlign) alignment, const bool clip)

Aligns one rectangle within another rectangle, using an alignment parameter. The relative coordinate systems of both rectangles are assumed to be the same. When clip is true, `rect` is also clipped by the constraint.

#### Parameters
 rect (inout)

The rectangle to align (in place), set to the aligned and optionally clipped rectangle

 inside\_rect

The rectangle in which to align `rect`

 alignment

Determines the alignment of `rect` within `inside_rect` by specifying what edges of should overlap.

 clip

Determines whether `rect` should be trimmed using the edges of `inside_rect` in case `rect` extends outside of the area that `inside_rect` covers after the alignment.

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

[GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) grect\_inset([GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) rect, [GEdgeInsets](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GEdgeInsets) insets)

Returns a rectangle that is shrinked or expanded by the given edge insets.

##### Notes

The rectangle is standardized and then the inset parameters are applied. If the resulting rectangle would have a negative height or width, a GRectZero is returned.

Use this function in together with the [GEdgeInsets](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GEdgeInsets) macro

```
GRect r\_inset\_all\_sides = grect\_inset(r, GEdgeInsets(10));GRect r\_inset\_vertical\_horizontal = grect\_inset(r, GEdgeInsets(10, 20));GRect r\_expand\_top\_right\_shrink\_bottom\_left = grect\_inset(r, GEdgeInsets(-10, -10, 10, 10));
```

#### Parameters
 rect

The rectangle that will be inset

 insets

The insets that will be applied

#### Returns

The resulting rectangle

[GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) grect\_inset([GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) rect, [GEdgeInsets](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GEdgeInsets) insets)

Returns a rectangle that is shrinked or expanded by the given edge insets.

##### Notes

The rectangle is standardized and then the inset parameters are applied. If the resulting rectangle would have a negative height or width, a GRectZero is returned.

Use this function in together with the [GEdgeInsets](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GEdgeInsets) macro

```
GRect r\_inset\_all\_sides = grect\_inset(r, GEdgeInsets(10));GRect r\_inset\_vertical\_horizontal = grect\_inset(r, GEdgeInsets(10, 20));GRect r\_expand\_top\_right\_shrink\_bottom\_left = grect\_inset(r, GEdgeInsets(-10, -10, 10, 10));
```

#### Parameters
 rect

The rectangle that will be inset

 insets

The insets that will be applied

#### Returns

The resulting rectangle

[GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) grect\_inset([GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) rect, [GEdgeInsets](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GEdgeInsets) insets)

Returns a rectangle that is shrunk or expanded by the given edge insets.

##### Notes

The rectangle is standardized and then the inset parameters are applied. If the resulting rectangle would have a negative height or width, a GRectZero is returned.

Use this function in together with the [GEdgeInsets](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GEdgeInsets) macro

```
GRect r\_inset\_all\_sides = grect\_inset(r, GEdgeInsets(10));GRect r\_inset\_vertical\_horizontal = grect\_inset(r, GEdgeInsets(10, 20));GRect r\_expand\_top\_right\_shrink\_bottom\_left = grect\_inset(r, GEdgeInsets(-10, -10, 10, 10));
```

#### Parameters
 rect

The rectangle that will be inset

 insets

The insets that will be applied

#### Returns

The resulting rectangle

## Data Structure Documentation

struct GBitmapDataRowInfo

Description of a single data row in the pixel data of a bitmap.

##### Note

This data type describes the actual pixel data of a bitmap and does not respect the bitmap's bounds.

#### Data Fields
uint8\_t \* data

Address of the byte at column 0 of a given data row in a bitmap. Use this to calculate the memory address of a pixel. For GBitmapFormat8BitCircular or GBitmapFormat8Bit this would be: `uint8_t *pixel_addr = row_info.addr + x`. Note that this byte can be outside of the valid range for this row. For example: The first valid pixel (`min_x=76`) of a row might start at 76 bytes after the given data pointer (assuming that 1 pixel is represented as 1 byte as in GBitmapFormat8BitCircular or GBitmapFormat8Bit).

int16\_t min\_x

The absolute column of a first valid pixel for a given data row.

int16\_t max\_x

The absolute column of the last valid pixel for a given data row. For optimization reasons the result can be anywhere between grect\_get\_max\_x(bitmap\_bounds) - 1 and the physical data boundary.

#### See Also
[gbitmap\_get\_data\_row\_info](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#gbitmap_get_data_row_info)  
[gbitmap\_get\_data](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#gbitmap_get_data)  
[gbitmap\_get\_bounds](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#gbitmap_get_bounds)

struct GEdgeInsets

Represents insets for four sides. Negative values mean a side extends.

#### Data Fields
int16\_t top

The inset at the top of an object.

int16\_t right

The inset at the right of an object.

int16\_t bottom

The inset at the bottom of an object.

int16\_t left

The inset at the left of an object.

#### See Also
[grect\_inset](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#grect_inset)

struct GPoint

Represents a point in a 2-dimensional coordinate system.

##### Note

Conventionally, the origin of Pebble's 2D coordinate system is in the upper, lefthand corner its x-axis extends to the right and its y-axis extends to the bottom of the screen.

#### Data Fields
int16\_t x

The x-coordinate.

int16\_t y

The y-coordinate.

struct GRect

Represents a rectangle and defining it using the origin of the upper-lefthand corner and its size.

#### Data Fields
[GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) origin

The coordinate of the upper-lefthand corner point of the rectangle.

[GSize](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GSize) size

The size of the rectangle.

struct GSize

Represents a 2-dimensional size.

#### Data Fields
int16\_t w

The width.

int16\_t h

The height.

## Union Documentation

struct GColor8

#### Data Fields
uint8\_t argbstruct GColor8 

## Enum Documentation

enum GBitmapFormat

The format of a GBitmap can either be 1-bit or 8-bit.

#### Enumerators
GBitmapFormat1BitGBitmapFormat8BitGBitmapFormat1BitPaletteGBitmapFormat2BitPaletteGBitmapFormat4BitPaletteGBitmapFormat8BitCircular

enum GAlign

Values to specify how two things should be aligned relative to each other.

![](https://developer.repebble.com/assets/images/docs/c/aplite/galign.png) ![](https://developer.repebble.com/assets/images/docs/c/aplite/galign.png) ![](https://developer.repebble.com/assets/images/docs/c/aplite/galign.png) ![](https://developer.repebble.com/assets/images/docs/c/aplite/galign.png) ![](https://developer.repebble.com/assets/images/docs/c/aplite/galign.png)

bitmap\_layer\_set\_alignment()

#### Enumerators
GAlignCenter

Align by centering.

GAlignTopLeft

Align by making the top edges overlap and left edges overlap.

GAlignTopRight

Align by making the top edges overlap and left edges overlap.

GAlignTop

Align by making the top edges overlap and centered horizontally.

GAlignLeft

Align by making the left edges overlap and centered vertically.

GAlignBottom

Align by making the bottom edges overlap and centered horizontally.

GAlignRight

Align by making the right edges overlap and centered vertically.

GAlignBottomRight

Align by making the bottom edges overlap and right edges overlap.

GAlignBottomLeft

Align by making the bottom edges overlap and left edges overlap.

enum GCompOp

Values to specify how the source image should be composited onto the destination image.

![](https://developer.repebble.com/assets/images/docs/c/aplite/compops.png) ![](https://developer.repebble.com/assets/images/docs/c/aplite/compops.png) ![](https://developer.repebble.com/assets/images/docs/c/aplite/compops.png) ![](https://developer.repebble.com/assets/images/docs/c/aplite/compops.png) ![](https://developer.repebble.com/assets/images/docs/c/aplite/compops.png)

Contrived example of how the different compositing modes affect drawing. Often, the "destination image" is the render buffer and thus contains the image of what has been drawn before or "underneath".

For color displays, only two compositing modes are supported, GCompOpAssign and GCompOpSet. The behavior of other compositing modes are undefined and may change in the future. Transparency can be achieved using GCompOpSet and requires pixel values with alpha value .a \< 3. bitmap\_layer\_set\_compositing\_mode() graphics\_context\_set\_compositing\_mode() graphics\_draw\_bitmap\_in\_rect() graphics\_draw\_rotated\_bitmap()

#### Enumerators
GCompOpAssign

Assign the pixel values of the source image to the destination pixels, effectively replacing the previous values for those pixels. For color displays, when drawing a palettized or 8-bit GBitmap image, the opacity value is ignored.

GCompOpAssignInverted

##### Note

For bitmaps with a format different from GBitmapFormat1Bit, this mode is not supported and the resulting behavior is undefined.

Assign the **inverted** pixel values of the source image to the destination pixels, effectively replacing the previous values for those pixels.

GCompOpOr

##### Note

For bitmaps with a format different from GBitmapFormat1Bit, this mode is not supported and the resulting behavior is undefined.

Use the boolean operator `OR` to composite the source and destination pixels. The visual result of this compositing mode is the source's white pixels are painted onto the destination and the source's black pixels are treated as clear.

GCompOpAnd

##### Note

For bitmaps with a format different from GBitmapFormat1Bit, this mode is not supported and the resulting behavior is undefined.

Use the boolean operator `AND` to composite the source and destination pixels. The visual result of this compositing mode is the source's black pixels are painted onto the destination and the source's white pixels are treated as clear.

GCompOpClear

##### Note

For bitmaps with a format different from GBitmapFormat1Bit, this mode is not supported and the resulting behavior is undefined.

Clears the bits in the destination image, using the source image as mask. The visual result of this compositing mode is that for the parts where the source image is white, the destination image will be painted black. Other parts will be left untouched.

GCompOpSet

##### Note

For bitmaps of the format GBitmapFormat1Bit, the visual result of this compositing mode is that for the parts where the source image is black, the destination image will be painted white. Other parts will be left untouched.

Sets the bits in the destination image, using the source image as mask. This mode is required to apply any transparency of your bitmap.

## Typedef Documentation

 typedef GColor8 GColor

 typedef struct GBitmap GBitmap

 typedef struct GBitmapSequence GBitmapSequence

 typedef struct GContext GContext

## Macro Definition Documentation

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GColorFromRGBA ( red, green, blue, alpha)

Convert RGBA to GColor.

#### Parameters
 red

Red value from 0 - 255

 green

Green value from 0 - 255

 blue

Blue value from 0 - 255

 alpha

Alpha value from 0 - 255

#### Returns

GColor created from the RGB values

#define GColorFromRGBA ( red, green, blue, alpha)

Convert RGBA to GColor.

#### Parameters
 red

Red value from 0 - 255

 green

Green value from 0 - 255

 blue

Blue value from 0 - 255

 alpha

Alpha value from 0 - 255

#### Returns

GColor created from the RGB values

#define GColorFromRGBA ( red, green, blue, alpha)

Convert RGBA to GColor.

#### Parameters
 red

Red value from 0 - 255

 green

Green value from 0 - 255

 blue

Blue value from 0 - 255

 alpha

Alpha value from 0 - 255

#### Returns

GColor created from the RGBA values

#define GColorFromRGB ( red, green, blue)

Convert RGB to GColor.

#### Parameters
 red

Red value from 0 - 255

 green

Green value from 0 - 255

 blue

Blue value from 0 - 255

#### Returns

GColor created from the RGB values

#define GColorFromHEX ( v)

Convert hex integer to GColor.

#### Parameters
 v

Integer hex value (e.g. 0x64ff46)

#### Returns

GColor created from the hex value

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define COLOR\_FALLBACK ( color, bw)

Convenience macro allowing use of a fallback color for black and white platforms. On color platforms, the first expression will be chosen, the second otherwise.

#define COLOR\_FALLBACK ( color, bw)

Convenience macro allowing use of a fallback color for black and white platforms. On color platforms, the first expression will be chosen, the second otherwise.

#define COLOR\_FALLBACK ( color, bw)

Convenience macro allowing use of a fallback color for black and white platforms. On color platforms, the first expression will be chosen, the second otherwise.

#define PBL\_IF\_RECT\_ELSE ( if\_true, if\_false)

Convenience macro to switch between two expression depending on the screen of the platform. On platforms with rectangular screen, the first expression will be chosen, the second otherwise.

#define PBL\_IF\_ROUND\_ELSE ( if\_true, if\_false)

Convenience macro to switch between two expression depending on the screen of the platform. On platforms with round screen, the first expression will be chosen, the second otherwise.

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define PBL\_IF\_BW\_ELSE ( if\_true, if\_false)

Convenience macro to switch between two expression depending on the screen of the platform. On black& white platforms, the first expression will be chosen, the second otherwise.

#define PBL\_IF\_BW\_ELSE ( if\_true, if\_false)

Convenience macro to switch between two expression depending on the screen of the platform. On black& white platforms, the first expression will be chosen, the second otherwise.

#define PBL\_IF\_BW\_ELSE ( if\_true, if\_false)

Convenience macro to switch between two expression depending on the screen of the platform. On black& white platforms, the first expression will be chosen, the second otherwise.

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define PBL\_IF\_COLOR\_ELSE ( if\_true, if\_false)

Convenience macro to switch between two expression depending on the screen of the platform. On color platforms, the first expression will be chosen, the second otherwise.

#define PBL\_IF\_COLOR\_ELSE ( if\_true, if\_false)

Convenience macro to switch between two expression depending on the screen of the platform. On color platforms, the first expression will be chosen, the second otherwise.

#define PBL\_IF\_COLOR\_ELSE ( if\_true, if\_false)

Convenience macro to switch between two expression depending on the screen of the platform. On color platforms, the first expression will be chosen, the second otherwise.

#define GPoint ( x, y)

Convenience macro to make a [GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint).

#define GPointZero [GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint)(0, 0)

Convenience macro to make a [GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) at (0, 0).

#define GSize ( w, h)

Convenience macro to make a [GSize](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GSize).

#define GSizeZero [GSize](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GSize)(0, 0)

Convenience macro to make a [GSize](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GSize) of (0, 0).

#define GRect ( x, y, w, h)

Convenience macro to make a [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect).

#define GRectZero [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect)(0, 0, 0, 0)

Convenience macro to make a [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) of ((0, 0), (0, 0)).

#define PLAY\_COUNT\_INFINITE UINT32\_MAX

Repeat Sequence or animation indefinitely.

#define PLAY\_DURATION\_INFINITE UINT32\_MAX

Duration of Sequence or animation is infinite.

#define GEdgeInsets4 ( t, r, b, l)

helper for [GEdgeInsets](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GEdgeInsets) macro

#define GEdgeInsets3 ( t, rl, b)

helper for [GEdgeInsets](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GEdgeInsets) macro

#define GEdgeInsets2 ( tb, rl)

helper for [GEdgeInsets](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GEdgeInsets) macro

#define GEdgeInsets1 ( trbl)

helper for [GEdgeInsets](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GEdgeInsets) macro

#define GEdgeInsetsN ( \_1, \_2, \_3, \_4, NAME, ...)

helper for [GEdgeInsets](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GEdgeInsets) macro

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define GEdgeInsets ( ...)

Convenience macro to make a [GEdgeInsets](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GEdgeInsets) This macro follows the CSS shorthand notation where you can call it with.

- just one value [GEdgeInsets(v1)](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GEdgeInsets) to configure all edges with v1 ([GEdgeInsets](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GEdgeInsets)){.top = v1, .right = v1, .bottom = v1, .left = v1}

- two values v1, v2 to configure a vertical and horizontal inset as ([GEdgeInsets](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GEdgeInsets)){.top = v1, .right = v2, .bottom = v1, .left = v2}

- three values v1, v2, v3 to configure it with ([GEdgeInsets](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GEdgeInsets)){.top = v1, .right = v2, .bottom = v3, .left = v2}

- four values v1, v2, v3, v4 to configure it with ([GEdgeInsets](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GEdgeInsets)){.top = v1, .right = v2, .bottom = v3, .left = v4} 

#### See Also

grect\_insets

#define GEdgeInsets ( ...)

Convenience macro to make a [GEdgeInsets](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GEdgeInsets) This macro follows the CSS shorthand notation where you can call it with.

- just one value [GEdgeInsets(v1)](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GEdgeInsets) to configure all edges with v1 ([GEdgeInsets](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GEdgeInsets)){.top = v1, .right = v1, .bottom = v1, .left = v1}

- two values v1, v2 to configure a vertical and horizontal inset as ([GEdgeInsets](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GEdgeInsets)){.top = v1, .right = v2, .bottom = v1, .left = v2}

- three values v1, v2, v3 to configure it with ([GEdgeInsets](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GEdgeInsets)){.top = v1, .right = v2, .bottom = v3, .left = v2}

- four values v1, v2, v3, v4 to configure it with ([GEdgeInsets](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GEdgeInsets)){.top = v1, .right = v2, .bottom = v3, .left = v4} 

#### See Also

grect\_insets

#define GEdgeInsets ( ...)

Convenience macro to make a [GEdgeInsets](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GEdgeInsets) This macro follows the CSS shorthand notation where you can call it with.

- just one value [GEdgeInsets(v1)](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GEdgeInsets) to configure all edges with v1 ([GEdgeInsets](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GEdgeInsets)){.top = v1, .right = v1, .bottom = v1, .left = v1}

- two values v1, v2 to configure a vertical and horizontal inset as ([GEdgeInsets](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GEdgeInsets)){.top = v1, .right = v2, .bottom = v1, .left = v2}

- three values v1, v2, v3 to configure it with ([GEdgeInsets](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GEdgeInsets)){.top = v1, .right = v2, .bottom = v3, .left = v2}

- four values v1, v2, v3, v4 to configure it with ([GEdgeInsets](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GEdgeInsets)){.top = v1, .right = v2, .bottom = v3, .left = v4} 

#### See Also
[grect\_inset](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#grect_inset)


---


---

# Layers

Source: https://developer.repebble.com/docs/c/User_Interface/Layers/

User interface layers for displaying graphic components

Layers are objects that can be displayed on a Pebble watchapp window, enabling users to see visual objects, like text or images. Each layer stores the information about its state necessary to draw or redraw the object that it represents and uses graphics routines along with this state to draw itself when asked. Layers can be used to display various graphics.

Layers are the basic building blocks for your application UI. Layers can be nested inside each other. Every window has a root layer which is always the topmost layer. You provide a function that is called to draw the content of the layer when needed; or you can use standard layers that are provided by the system, such as text layer, image layer, menu layer, action bar layer, and so on.

The Pebble layer hierarchy is the list of things that need to be drawn to the screen. Multiple layers can be arranged into a hierarchy. This enables ordering (front to back), layout and hierarchy. Through relative positioning, visual objects that are grouped together by adding them into the same layer can be moved all at once. This means that the child layers will move accordingly. If a parent layer has clipping enabled, all the children will be clipped to the frame of the parent.

Pebble OS provides convenience layers with built-in logic for displaying different graphic components, like text and bitmap layers.

Refer to the

[User Interface Layers chapter in the Pebble Developer Guides](https://developer.repebble.com/guides/user-interfaces/layers.md)
 (chapter "Layers") for a conceptual overview of Layers and relevant code examples. 

The Modules listed here contain what can be thought of conceptually as subclasses of Layer. The listed types can be safely type-casted to `Layer` (or `Layer *` in case of a pointer). The `layer_...` functions can then be used with the data structures of these subclasses.   
 For example, the following is legal:

```
TextLayer \*text\_layer;...layer\_set\_hidden((Layer \*)text\_layer, true);
```

## Modules

#### [ActionBarLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/ActionBarLayer.md)

Vertical, bar-shaped control widget on the right edge of the window

#### [BitmapLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/BitmapLayer.md)

Layer that displays a bitmap image.

#### [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md)

Layer that displays a standard list menu. Data is provided using callbacks.

#### [RotBitmapLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/RotBitmapLayer.md)

Layer that displays a rotated bitmap image.

#### [ScrollLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md)

Layer that scrolls its contents, animated.

#### [SimpleMenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/SimpleMenuLayer.md)

Wrapper around [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md), that uses static data to display a list menu.

#### [StatusBarLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/StatusBarLayer.md)

Layer that serves as a configurable status bar.

#### [TextLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md)

Layer that displays and formats a text string.

## Function Documentation

Layer \* layer\_create([GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) frame)

Creates a layer on the heap and sets its frame and bounds. Default values:

- `bounds` : origin (0, 0) and a size equal to the frame that is passed in.

- `clips` : `true`

- `hidden` : `false`

- `update_proc` : `NULL` (draws nothing) 

#### Parameters
 frame

The frame at which the layer should be initialized.

#### Returns

A pointer to the layer. `NULL` if the layer could not be created

#### See Also
[layer\_set\_frame()](https://developer.repebble.com/docs/c/User_Interface/Layers.md#layer_set_frame)  
[layer\_set\_bounds()](https://developer.repebble.com/docs/c/User_Interface/Layers.md#layer_set_bounds)

Layer \* layer\_create\_with\_data([GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) frame, [size\_t](https://developer.repebble.com/docs/c/Standard_C/Memory.md#size_t) data\_size)

Creates a layer on the heap with extra space for callback data, and set its frame andbounds. Default values:

- `bounds` : origin (0, 0) and a size equal to the frame that is passed in.

- `clips` : `true`

- `hidden` : `false`

- `update_proc` : `NULL` (draws nothing) 

#### Parameters
 frame

The frame at which the layer should be initialized.

 data\_size

The size (in bytes) of memory to allocate for callback data.

#### Returns

A pointer to the layer. `NULL` if the layer could not be created

#### See Also
[layer\_create()](https://developer.repebble.com/docs/c/User_Interface/Layers.md#layer_create)  
[layer\_set\_frame()](https://developer.repebble.com/docs/c/User_Interface/Layers.md#layer_set_frame)  
[layer\_set\_bounds()](https://developer.repebble.com/docs/c/User_Interface/Layers.md#layer_set_bounds)

void layer\_destroy(Layer \* layer)

Destroys a layer previously created by layer\_create.

void layer\_mark\_dirty(Layer \* layer)

Marks the complete layer as "dirty", awaiting to be asked by the system to redraw itself. Typically, this function is called whenever state has changed that affects what the layer is displaying.

- The layer's `.update_proc` will not be called before this function returns, but will be called asynchronously, shortly.

- Internally, a call to this function will schedule a re-render of the window that the layer belongs to. In effect, all layers in that window's layer hierarchy will be asked to redraw.

- If an earlier re-render request is still pending, this function is a no-op. 

#### Parameters
 layer

The layer to mark dirty

void layer\_set\_update\_proc(Layer \* layer, [LayerUpdateProc](https://developer.repebble.com/docs/c/User_Interface/Layers.md#LayerUpdateProc) update\_proc)

Sets the layer's render function. The system will call the `update_proc` automatically when the layer needs to redraw itself, see also [layer\_mark\_dirty()](https://developer.repebble.com/docs/c/User_Interface/Layers.md#layer_mark_dirty).

#### Parameters
 layer

Pointer to the layer structure.

 update\_proc

Pointer to the function that will be called when the layer needs to be rendered. Typically, one performs a series of drawing commands in the implementation of the `update_proc`, see [Drawing Primitives](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md), [Drawing Paths](https://developer.repebble.com/docs/c/Graphics/Drawing_Paths.md) and [Drawing Text](https://developer.repebble.com/docs/c/Graphics/Drawing_Text.md).

void layer\_set\_frame(Layer \* layer, [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) frame)

Sets the frame of the layer, which is it's bounding box relative to the coordinate system of its parent layer. The size of the layer's bounds will be extended automatically, so that the bounds cover the new frame.

#### Parameters
 layer

The layer for which to set the frame

 frame

The new frame

#### See Also
[layer\_set\_bounds()](https://developer.repebble.com/docs/c/User_Interface/Layers.md#layer_set_bounds)

[GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) layer\_get\_frame(const Layer \* layer)

Gets the frame of the layer, which is it's bounding box relative to the coordinate system of its parent layer. If the frame has changed, [layer\_mark\_dirty()](https://developer.repebble.com/docs/c/User_Interface/Layers.md#layer_mark_dirty) will be called automatically.

#### Parameters
 layer

The layer for which to get the frame

#### Returns

The frame of the layer

#### See Also
[layer\_set\_frame](https://developer.repebble.com/docs/c/User_Interface/Layers.md#layer_set_frame)

void layer\_set\_bounds(Layer \* layer, [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) bounds)

Sets the bounds of the layer, which is it's bounding box relative to its frame. If the bounds has changed, [layer\_mark\_dirty()](https://developer.repebble.com/docs/c/User_Interface/Layers.md#layer_mark_dirty) will be called automatically.

#### Parameters
 layer

The layer for which to set the bounds

 bounds

The new bounds

#### See Also
[layer\_set\_frame()](https://developer.repebble.com/docs/c/User_Interface/Layers.md#layer_set_frame)

[GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) layer\_get\_bounds(const Layer \* layer)

Gets the bounds of the layer.

#### Parameters
 layer

The layer for which to get the bounds

#### Returns

The bounds of the layer

#### See Also
[layer\_set\_bounds](https://developer.repebble.com/docs/c/User_Interface/Layers.md#layer_set_bounds)

[GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) layer\_get\_unobstructed\_bounds(const Layer \* layer)

Get the largest unobstructed bounds rectangle of a layer.

#### Parameters
 layer

The layer for which to get the unobstructed bounds.

#### Returns

The unobstructed bounds of the layer.

#### See Also
[UnobstructedArea](https://developer.repebble.com/docs/c/User_Interface/UnobstructedArea.md)

[GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) layer\_convert\_point\_to\_screen(const Layer \* layer, [GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) point)

Converts a point from the layer's local coordinate system to screen coordinates.

##### Note

If the layer isn't part of the view hierarchy the result is undefined.

#### Parameters
 layer

The view whose coordinate system will be used to convert the value to the screen.

 point

A point specified in the local coordinate system (bounds) of the layer.

#### Returns

The point converted to the coordinate system of the screen.

[GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) layer\_convert\_rect\_to\_screen(const Layer \* layer, [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) rect)

Converts a rectangle from the layer's local coordinate system to screen coordinates.

##### Note

If the layer isn't part of the view hierarchy the result is undefined.

#### Parameters
 layer

The view whose coordinate system will be used to convert the value to the screen.

 rect

A rectangle specified in the local coordinate system (bounds) of the layer.

#### Returns

The rectangle converted to the coordinate system of the screen.

struct Window \* layer\_get\_window(const Layer \* layer)

Gets the window that the layer is currently attached to.

#### Parameters
 layer

The layer for which to get the window

#### Returns

The window that this layer is currently attached to, or `NULL` if it has not been added to a window's layer hierarchy.

#### See Also
[window\_get\_root\_layer()](https://developer.repebble.com/docs/c/User_Interface/Window.md#window_get_root_layer)  
[layer\_add\_child()](https://developer.repebble.com/docs/c/User_Interface/Layers.md#layer_add_child)

void layer\_remove\_from\_parent(Layer \* child)

Removes the layer from its current parent layer If removed successfully, the child's parent layer will be marked dirty automatically.

#### Parameters
 child

The layer to remove

void layer\_remove\_child\_layers(Layer \* parent)

Removes child layers from given layer If removed successfully, the child's parent layer will be marked dirty automatically.

#### Parameters
 parent

The layer from which to remove all child layers

void layer\_add\_child(Layer \* parent, Layer \* child)

Adds the child layer to a given parent layer, making it appear in front of its parent and in front of any existing child layers of the parent. If the child layer was already part of a layer hierarchy, it will be removed from its old parent first. If added successfully, the parent (and children) will be marked dirty automatically.

#### Parameters
 parent

The layer to which to add the child layer

 child

The layer to add to the parent layer

void layer\_insert\_below\_sibling(Layer \* layer\_to\_insert, Layer \* below\_sibling\_layer)

Inserts the layer as a sibling behind another layer. If the layer to insert was already part of a layer hierarchy, it will be removed from its old parent first. The below\_layer has to be a child of a parent layer, otherwise this function will be a noop. If inserted successfully, the parent (and children) will be marked dirty automatically.

#### Parameters
 layer\_to\_insert

The layer to insert into the hierarchy

 below\_sibling\_layer

The layer that will be used as the sibling layer above which the insertion will take place

void layer\_insert\_above\_sibling(Layer \* layer\_to\_insert, Layer \* above\_sibling\_layer)

Inserts the layer as a sibling in front of another layer. The above\_layer has to be a child of a parent layer, otherwise this function will be a noop. If inserted successfully, the parent (and children) will be marked dirty automatically.

#### Parameters
 layer\_to\_insert

The layer to insert into the hierarchy

 above\_sibling\_layer

The layer that will be used as the sibling layer below which the insertion will take place

void layer\_set\_hidden(Layer \* layer, bool hidden)

Sets the visibility of the layer. If the visibility has changed, [layer\_mark\_dirty()](https://developer.repebble.com/docs/c/User_Interface/Layers.md#layer_mark_dirty) will be called automatically on the parent layer.

#### Parameters
 layer

The layer for which to set the visibility

 hidden

Supply `true` to make the layer hidden, or `false` to make it non-hidden.

bool layer\_get\_hidden(const Layer \* layer)

Gets the visibility of the layer.

#### Parameters
 layer

The layer for which to get the visibility

#### Returns

True if the layer is hidden, false if it is not hidden.

void layer\_set\_clips(Layer \* layer, bool clips)

Sets whether clipping is enabled for the layer. If enabled, whatever the layer _and its children_ will draw using their `.update_proc` callbacks, will be clipped by the this layer's frame. If the clipping has changed, [layer\_mark\_dirty()](https://developer.repebble.com/docs/c/User_Interface/Layers.md#layer_mark_dirty) will be called automatically.

#### Parameters
 layer

The layer for which to set the clipping property

 clips

Supply `true` to make the layer clip to its frame, or `false` to make it non-clipping.

bool layer\_get\_clips(const Layer \* layer)

Gets whether clipping is enabled for the layer. If enabled, whatever the layer _and its children_ will draw using their `.update_proc` callbacks, will be clipped by the this layer's frame.

#### Parameters
 layer

The layer for which to get the clipping property

#### Returns

True if clipping is enabled for the layer, false if clipping is not enabled for the layer.

void \* layer\_get\_data(const Layer \* layer)

Gets the data from a layer that has been created with an extra data region.

#### Parameters
 layer

The layer to get the data region from.

#### Returns

A void pointer to the data region.

## Typedef Documentation

 typedef struct Layer Layer

 typedef void(\* LayerUpdateProc)(struct Layer \*layer, GContext \*ctx) 

Function signature for a Layer's render callback (the name of the type is derived from the words 'update procedure'). The system will call the `.update_proc` callback whenever the Layer needs to be rendered.

#### Parameters
 layer

The layer that needs to be rendered

 ctx

The destination graphics context to draw into

#### See Also
[Graphics](https://developer.repebble.com/docs/c/Graphics.md)  
[layer\_set\_update\_proc()](https://developer.repebble.com/docs/c/User_Interface/Layers.md#layer_set_update_proc)


---


---

# MenuLayer

Source: https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer/

Layer that displays a standard list menu. Data is provided using callbacks.

![](https://developer.repebble.com/assets/images/docs/c/aplite/menu_layer.png) ![](https://developer.repebble.com/assets/images/docs/c/aplite/menu_layer.png) ![](https://developer.repebble.com/assets/images/docs/c/aplite/menu_layer.png) ![](https://developer.repebble.com/assets/images/docs/c/aplite/menu_layer.png) ![](https://developer.repebble.com/assets/images/docs/c/aplite/menu_layer.png)

### Key Points

- The familiar list-style menu widget, as used throughout the Pebble user interface.

- Built on top of [ScrollLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md), inheriting all its goodness like animated scrolling, automatic "more content" shadow indicators, etc.

- All data needed to render the menu is requested on-demand via callbacks, to avoid the need to keep a lot of data in memory.

- Support for "sections". A section is a group of items, visually separated by a header with the name at the top of the section.

- Variable heights: each menu item cell and each section header can have its own height. The heights are provided by callbacks.

- Deviation from the Layer system for cell drawing: Each menu item does _not_ have its own Layer (to minimize memory usage). Instead, a drawing callback is set onto the [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) that is responsible for drawing each menu item. The [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) will call this callback for each menu item that is visible and needs to be rendered.

- Cell and header drawing can be customized by implementing a custom drawing callback.

- A few "canned" menu cell drawing functions are provided for convenience, which support the default menu cell layout with a title, optional subtitle and icon.

For short, static list menus, consider using [SimpleMenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/SimpleMenuLayer.md).

## Function Documentation

void menu\_cell\_basic\_draw(GContext \* ctx, const Layer \* cell\_layer, const char \* title, const char \* subtitle, GBitmap \* icon)

Section drawing function to draw a basic section cell with the title, subtitle, and icon of the section. Call this function inside the `.draw_row` callback implementation, see [MenuLayerCallbacks](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuLayerCallbacks). Note that if the size of `cell_layer` is too small to fit all of the cell items specified, not all of them may be drawn.

#### Parameters
 ctx

The destination graphics context

 cell\_layer

The layer of the cell to draw

 title

If non-null, draws a title in larger text (24 points, bold Raster Gothic system font).

 subtitle

If non-null, draws a subtitle in smaller text (18 points, Raster Gothic system font). If `NULL`, the title will be centered vertically inside the menu cell.

 icon

If non-null, draws an icon to the left of the text. If `NULL`, the icon will be omitted and the leftover space is used for the title and subtitle.

void menu\_cell\_title\_draw(GContext \* ctx, const Layer \* cell\_layer, const char \* title)

Cell drawing function to draw a basic menu cell layout with title, subtitle Cell drawing function to draw a menu cell layout with only one big title. Call this function inside the `.draw_row` callback implementation, see [MenuLayerCallbacks](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuLayerCallbacks).

#### Parameters
 ctx

The destination graphics context

 cell\_layer

The layer of the cell to draw

 title

If non-null, draws a title in larger text (28 points, bold Raster Gothic system font).

void menu\_cell\_basic\_header\_draw(GContext \* ctx, const Layer \* cell\_layer, const char \* title)

Section header drawing function to draw a basic section header cell layout with the title of the section. Call this function inside the `.draw_header` callback implementation, see [MenuLayerCallbacks](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuLayerCallbacks).

#### Parameters
 ctx

The destination graphics context

 cell\_layer

The layer of the cell to draw

 title

If non-null, draws the title in small text (14 points, bold Raster Gothic system font).

int16\_t menu\_index\_compare(const [MenuIndex](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuIndex) \* a, const [MenuIndex](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuIndex) \* b)

Comparator function to determine the order of two [MenuIndex](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuIndex) values.

#### Parameters
 a

Pointer to the menu index of the first item

 b

Pointer to the menu index of the second item

#### Returns

0 if A and B are equal, 1 if A has a higher section & row combination than B or else -1

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

MenuLayer \* menu\_layer\_create([GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) frame)

Creates a new [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) on the heap and initalizes it with the default values.

- Clips: `true`

- Hidden: `false`

- Content size: `frame.size`

- Content offset: [GPointZero](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPointZero)

- Callbacks: None (`NULL` for each one)

- Callback context: `NULL`

- After the relevant callbacks are called to populate the menu, the item at [MenuIndex(0, 0)](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuIndex) will be selected initially. 

#### Returns

A pointer to the [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md). `NULL` if the [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) could not be created

MenuLayer \* menu\_layer\_create([GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) frame)

Creates a new [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) on the heap and initalizes it with the default values.

- Clips: `true`

- Hidden: `false`

- Content size: `frame.size`

- Content offset: [GPointZero](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPointZero)

- Callbacks: None (`NULL` for each one)

- Callback context: `NULL`

- After the relevant callbacks are called to populate the menu, the item at [MenuIndex(0, 0)](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuIndex) will be selected initially. 

#### Returns

A pointer to the [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md). `NULL` if the [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) could not be created

MenuLayer \* menu\_layer\_create([GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) frame)

Creates a new [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) on the heap and initializes it with the default values.

- Clips: `true`

- Hidden: `false`

- Content size: `frame.size`

- Content offset: [GPointZero](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPointZero)

- Callbacks: None (`NULL` for each one)

- Callback context: `NULL`

- After the relevant callbacks are called to populate the menu, the item at [MenuIndex(0, 0)](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuIndex) will be selected initially. 

#### Returns

A pointer to the [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md). `NULL` if the [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) could not be created

void menu\_layer\_destroy(MenuLayer \* menu\_layer)

Destroys a [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) previously created by menu\_layer\_create.

Layer \* menu\_layer\_get\_layer(const MenuLayer \* menu\_layer)

Gets the "root" Layer of the [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md), which is the parent for the sub- layers used for its implementation.

#### Parameters
 menu\_layer

Pointer to the MenuLayer for which to get the "root" Layer

#### Returns

The "root" Layer of the [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md).

ScrollLayer \* menu\_layer\_get\_scroll\_layer(const MenuLayer \* menu\_layer)

Gets the ScrollLayer of the [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md), which is the layer responsible for the scrolling of the [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md).

#### Parameters
 menu\_layer

Pointer to the [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) for which to get the ScrollLayer

#### Returns

The ScrollLayer of the [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md).

void menu\_layer\_set\_callbacks(MenuLayer \* menu\_layer, void \* callback\_context, [MenuLayerCallbacks](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuLayerCallbacks) callbacks)

Sets the callbacks for the MenuLayer.

#### Parameters
 menu\_layer

Pointer to the [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) for which to set the callbacks and callback context.

 callback\_context

The new callback context. This is passed into each of the callbacks and can be set to point to application provided data.

 callbacks

The new callbacks for the [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md). The storage for this data structure must be long lived. Therefore, it cannot be stack-allocated.

#### See Also
[MenuLayerCallbacks](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuLayerCallbacks)

void menu\_layer\_set\_click\_config\_onto\_window(MenuLayer \* menu\_layer, struct Window \* window)

Convenience function to set the [ClickConfigProvider](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ClickConfigProvider) callback on the given window to the [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) internal click config provider. This internal click configuration provider, will set up the default UP & DOWN scrolling / menu item selection behavior. This function calls [scroll\_layer\_set\_click\_config\_onto\_window](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md#scroll_layer_set_click_config_onto_window) to accomplish this.

Click and long click events for the SELECT button can be handled by installing the appropriate callbacks using [menu\_layer\_set\_callbacks()](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_layer_set_callbacks). This is a deviation from the usual click configuration provider pattern.

#### Parameters
 menu\_layer

The [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) that needs to receive click events.

 window

The window for which to set the click configuration.

#### See Also
[Clicks](https://developer.repebble.com/docs/c/User_Interface/Clicks.md)  
[window\_set\_click\_config\_provider\_with\_context()](https://developer.repebble.com/docs/c/User_Interface/Window.md#window_set_click_config_provider_with_context)  
[scroll\_layer\_set\_click\_config\_onto\_window()](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md#scroll_layer_set_click_config_onto_window)

void menu\_layer\_set\_selected\_next(MenuLayer \* menu\_layer, bool up, [MenuRowAlign](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuRowAlign) scroll\_align, bool animated)

Selects the next or previous item, relative to the current selection.

##### Note

If there is no next/previous item, this function is a no-op.

#### Parameters
 menu\_layer

The [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) for which to select the next item

 up

Supply `false` to select the next item in the list (downwards), or `true` to select the previous item in the list (upwards).

 scroll\_align

The alignment of the new selection

 animated

Supply `true` to animate changing the selection, or `false` to change the selection instantly.

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

void menu\_layer\_set\_selected\_index(MenuLayer \* menu\_layer, [MenuIndex](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuIndex) index, [MenuRowAlign](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuRowAlign) scroll\_align, bool animated)

Selects the item with given [MenuIndex](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuIndex).

##### Note

If the section and/or row index exceeds the avaible number of sections or resp. rows, the exceeding index/indices will be capped, effectively selecting the last section and/or row, resp.

#### Parameters
 menu\_layer

The [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) for which to change the selection

 index

The index of the item to select

 scroll\_align

The alignment of the new selection

 animated

Supply `true` to animate changing the selection, or `false` to change the selection instantly.

void menu\_layer\_set\_selected\_index(MenuLayer \* menu\_layer, [MenuIndex](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuIndex) index, [MenuRowAlign](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuRowAlign) scroll\_align, bool animated)

Selects the item with given [MenuIndex](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuIndex).

##### Note

If the section and/or row index exceeds the avaible number of sections or resp. rows, the exceeding index/indices will be capped, effectively selecting the last section and/or row, resp.

#### Parameters
 menu\_layer

The [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) for which to change the selection

 index

The index of the item to select

 scroll\_align

The alignment of the new selection

 animated

Supply `true` to animate changing the selection, or `false` to change the selection instantly.

void menu\_layer\_set\_selected\_index(MenuLayer \* menu\_layer, [MenuIndex](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuIndex) index, [MenuRowAlign](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuRowAlign) scroll\_align, bool animated)

Selects the item with given [MenuIndex](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuIndex).

##### Note

If the section and/or row index exceeds the available number of sections or resp. rows, the exceeding index/indices will be capped, effectively selecting the last section and/or row, resp.

#### Parameters
 menu\_layer

The [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) for which to change the selection

 index

The index of the item to select

 scroll\_align

The alignment of the new selection

 animated

Supply `true` to animate changing the selection, or `false` to change the selection instantly.

[MenuIndex](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuIndex) menu\_layer\_get\_selected\_index(const MenuLayer \* menu\_layer)

Gets the [MenuIndex](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuIndex) of the currently selected menu item.

##### Note

This function should not be used to determine whether a cell should be highlighted or not. See [menu\_cell\_layer\_is\_highlighted](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_cell_layer_is_highlighted) for more information.

#### Parameters
 menu\_layer

The [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) for which to get the current selected index.

#### See Also
[menu\_cell\_layer\_is\_highlighted](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_cell_layer_is_highlighted)

void menu\_layer\_reload\_data(MenuLayer \* menu\_layer)

Reloads the data of the menu. This causes the menu to re-request the menu item data, by calling the relevant callbacks. The current selection and scroll position will not be changed. See the note with [menu\_layer\_set\_selected\_index()](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_layer_set_selected_index) for the behavior if the old selection is no longer valid.

#### Parameters
 menu\_layer

The [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) for which to reload the data.

bool menu\_cell\_layer\_is\_highlighted(const Layer \* cell\_layer)

Returns whether or not the given cell layer is highlighted. Using this for determining highlight behaviour is preferable to using [menu\_layer\_get\_selected\_index](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_layer_get_selected_index). Row drawing callbacks may be invoked multiple times with a different highlight status on the same cell in order to handle partially highlighted cells during animation.

#### Parameters
 cell\_layer

The [Layers](https://developer.repebble.com/docs/c/User_Interface/Layers.md) for the cell to check highlight status.

#### Returns

true if the given cell layer is highlighted in the menu.

void menu\_layer\_set\_normal\_colors(MenuLayer \* menu\_layer, GColor background, GColor foreground)

Set the default colors to be used for cells when it is in a normal state (not highlighted). The GContext's text and fill colors will be set appropriately prior to calling the `.draw_row` callback. If this function is not explicitly called on a [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md), it will default to white background with black foreground.

#### Parameters
 menu\_layer

The [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) for which to set the colors.

 background

The color to be used for the background of the cell.

 foreground

The color to be used for the foreground and text of the cell.

#### See Also
[menu\_layer\_set\_highlight\_colors](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_layer_set_highlight_colors)

void menu\_layer\_set\_highlight\_colors(MenuLayer \* menu\_layer, GColor background, GColor foreground)

Set the default colors to be used for cells when it is in a highlighted state. The GContext's text and fill colors will be set appropriately prior to calling the `.draw_row` callback. If this function is not explicitly called on a [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md), it will default to black background with white foreground.

#### Parameters
 menu\_layer

The [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) for which to set the colors.

 background

The color to be used for the background of the cell.

 foreground

The color to be used for the foreground and text of the cell.

#### See Also
[menu\_layer\_set\_normal\_colors](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_layer_set_normal_colors)

void menu\_layer\_pad\_bottom\_enable(MenuLayer \* menu\_layer, bool enable)

This enables or disables padding at the bottom of the [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md). Padding at the bottom of the layer keeps the bottom item from being at the very bottom of the screen. Padding is turned on by default for all MenuLayers. The color of the padded area will be the background color set using [menu\_layer\_set\_normal\_colors()](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_layer_set_normal_colors). To color the padding a different color, use [MenuLayerDrawBackgroundCallback](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuLayerDrawBackgroundCallback).

#### Parameters
 menu\_layer

The menu layer for which to enable or disable the padding.

 enable

True = enable padding, False = disable padding.

bool menu\_layer\_get\_center\_focused(MenuLayer \* menu\_layer)

True, if the [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) generally scrolls such that the selected row is in the center.

#### See Also
[menu\_layer\_set\_center\_focused](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_layer_set_center_focused)

void menu\_layer\_set\_center\_focused(MenuLayer \* menu\_layer, bool center\_focused)

Controls if the [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) generally scrolls such that the selected row is in the center. For platforms with a round display (PBL\_ROUND) the default is true, otherwise false is the default.

#### Parameters
 menu\_layer

The menu layer for which to enable or disable the behavior.

 center\_focused

true = enable the mode, false = disable it.

#### See Also
[menu\_layer\_get\_center\_focused](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_layer_get_center_focused)

bool menu\_layer\_is\_index\_selected(const MenuLayer \* menu\_layer, [MenuIndex](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuIndex) \* index)

Returns whether or not the specified cell index is currently selected.

##### Note

This function should not be used to determine whether a cell is highlighted or not. See [menu\_cell\_layer\_is\_highlighted](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_cell_layer_is_highlighted) for more information.

#### Parameters
 menu\_layer

The [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) to use when determining if the index is selected.

 index

The [MenuIndex](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuIndex) of the cell to check for selection.

## Data Structure Documentation

struct MenuCellSpan

#### Data Fields
int16\_t yint16\_t hint16\_t sep[MenuIndex](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuIndex) index

struct MenuIndex

Data structure to represent an menu item's position in a menu, by specifying the section index and the row index within that section.

#### Data Fields
[uint16\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint16_t) section

The index of the section.

[uint16\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint16_t) row

The index of the row within the section with index `.section`

struct MenuLayerCallbacks

Data structure containing all the callbacks of a [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md).

#### Data Fields
[MenuLayerGetNumberOfSectionsCallback](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuLayerGetNumberOfSectionsCallback) get\_num\_sections

Callback that gets called to get the number of sections in the menu. This can get called at various moments throughout the life of a menu.

##### Note

When `NULL`, the number of sections defaults to 1.

[MenuLayerGetNumberOfRowsInSectionsCallback](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuLayerGetNumberOfRowsInSectionsCallback) get\_num\_rows

Callback that gets called to get the number of rows in a section. This can get called at various moments throughout the life of a menu.

##### Note

Must be set to a valid callback; `NULL` causes undefined behavior.

[MenuLayerGetCellHeightCallback](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuLayerGetCellHeightCallback) get\_cell\_height

Callback that gets called to get the height of a cell. This can get called at various moments throughout the life of a menu.

##### Note

When `NULL`, the default height of `MENU_CELL_BASIC_CELL_HEIGHT` pixels is used. Developers may wish to use [MENU\_CELL\_ROUND\_FOCUSED\_SHORT\_CELL\_HEIGHT](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MENU_CELL_ROUND_FOCUSED_SHORT_CELL_HEIGHT) and [MENU\_CELL\_ROUND\_UNFOCUSED\_SHORT\_CELL\_HEIGHT](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MENU_CELL_ROUND_UNFOCUSED_SHORT_CELL_HEIGHT) on a round display to respect the system aesthetic.

[MenuLayerGetHeaderHeightCallback](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuLayerGetHeaderHeightCallback) get\_header\_height

Callback that gets called to get the height of a section header. This can get called at various moments throughout the life of a menu.

##### Note

When `NULL`, the default height of 0 pixels is used. This disables section headers.

[MenuLayerDrawRowCallback](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuLayerDrawRowCallback) draw\_row

Callback that gets called to render a menu item. This gets called for each menu item, every time it needs to be re-rendered.

##### Note

Must be set to a valid callback; `NULL` causes undefined behavior.

[MenuLayerDrawHeaderCallback](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuLayerDrawHeaderCallback) draw\_header

Callback that gets called to render a section header. This gets called for each section header, every time it needs to be re-rendered.

##### Note

Must be set to a valid callback, unless `.get_header_height` is `NULL`. Causes undefined behavior otherwise.

[MenuLayerSelectCallback](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuLayerSelectCallback) select\_click

Callback that gets called when the user triggers a click with the SELECT button.

##### Note

When `NULL`, click events for the SELECT button are ignored.

[MenuLayerSelectCallback](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuLayerSelectCallback) select\_long\_click

Callback that gets called when the user triggers a long click with the SELECT button.

##### Note

When `NULL`, long click events for the SELECT button are ignored.

[MenuLayerSelectionChangedCallback](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuLayerSelectionChangedCallback) selection\_changed

Callback that gets called whenever the selection changes.

##### Note

When `NULL`, selection change events are ignored.

[MenuLayerGetSeparatorHeightCallback](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuLayerGetSeparatorHeightCallback) get\_separator\_height

Callback that gets called to get the height of a separator This can get called at various moments throughout the life of a menu.

##### Note

When `NULL`, the default height of 0 is used.

[MenuLayerDrawSeparatorCallback](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuLayerDrawSeparatorCallback) draw\_separator

Callback that gets called to render a separator. This gets called for each separator, every time it needs to be re-rendered.

##### Note

Must be set to a valid callback, unless `.get_separator_height` is `NULL`. Causes undefined behavior otherwise.

[MenuLayerSelectionWillChangeCallback](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuLayerSelectionWillChangeCallback) selection\_will\_change

Callback that gets called before the selected cell changes. This gets called before the selected item in the MenuLayer is changed, and will allow for the selected cell to be overridden. This allows for skipping cells in the menu, locking selection onto a given item,.

[MenuLayerDrawBackgroundCallback](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuLayerDrawBackgroundCallback) draw\_background

Callback that gets called before any cells are drawn. This supports two states, either highlighted or not highlighted. If highlighted is specified, it is expected to be colored in the same style as the menu's cells are. If this callback is not specified, it will default to the colors set with [menu\_layer\_set\_normal\_colors](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_layer_set_normal_colors) and [menu\_layer\_set\_highlight\_colors](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_layer_set_highlight_colors).

## Enum Documentation

enum MenuRowAlign

Values to specify how a (selected) row should be aligned relative to the visible area of the [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md).

#### Enumerators
MenuRowAlignNone

Don't align or update the scroll offset of the [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md).

MenuRowAlignCenter

Scroll the contents of the [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) in such way that the selected row is centered relative to the visible area.

MenuRowAlignTop

Scroll the contents of the [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) in such way that the selected row is at the top of the visible area.

MenuRowAlignBottom

Scroll the contents of the [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) in such way that the selected row is at the bottom of the visible area.

## Typedef Documentation

 typedef struct MenuLayer MenuLayer

 typedef [uint16\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint16_t)(\* MenuLayerGetNumberOfSectionsCallback)(struct MenuLayer \*menu\_layer, void \*callback\_context) 

Function signature for the callback to get the number of sections in a menu.

#### Parameters
 menu\_layer

The [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) for which the data is requested

 callback\_context

The callback context

#### Returns

The number of sections in the menu

#### See Also
[menu\_layer\_set\_callbacks()](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_layer_set_callbacks)  
[MenuLayerCallbacks](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuLayerCallbacks)

 typedef [uint16\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint16_t)(\* MenuLayerGetNumberOfRowsInSectionsCallback)(struct MenuLayer \*menu\_layer, uint16\_t section\_index, void \*callback\_context) 

Function signature for the callback to get the number of rows in a given section in a menu.

#### Parameters
 menu\_layer

The [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) for which the data is requested

 section\_index

The index of the section of the menu for which the number of items it contains is requested

 callback\_context

The callback context

#### Returns

The number of rows in the given section in the menu

#### See Also
[menu\_layer\_set\_callbacks()](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_layer_set_callbacks)  
[MenuLayerCallbacks](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuLayerCallbacks)

 typedef int16\_t(\* MenuLayerGetCellHeightCallback)(struct MenuLayer \*menu\_layer, MenuIndex \*cell\_index, void \*callback\_context) 

Function signature for the callback to get the height of the menu cell at a given index.

#### Parameters
 menu\_layer

The [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) for which the data is requested

 cell\_index

The [MenuIndex](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuIndex) for which the cell height is requested

 callback\_context

The callback context

#### Returns

The height of the cell at the given [MenuIndex](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuIndex)

#### See Also
[menu\_layer\_set\_callbacks()](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_layer_set_callbacks)  
[MenuLayerCallbacks](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuLayerCallbacks)

 typedef int16\_t(\* MenuLayerGetHeaderHeightCallback)(struct MenuLayer \*menu\_layer, uint16\_t section\_index, void \*callback\_context) 

Function signature for the callback to get the height of the section header at a given section index.

#### Parameters
 menu\_layer

The [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) for which the data is requested

 section\_index

The index of the section for which the header height is requested

 callback\_context

The callback context

#### Returns

The height of the section header at the given section index

#### See Also
[menu\_layer\_set\_callbacks()](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_layer_set_callbacks)  
[MenuLayerCallbacks](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuLayerCallbacks)

 typedef int16\_t(\* MenuLayerGetSeparatorHeightCallback)(struct MenuLayer \*menu\_layer, MenuIndex \*cell\_index, void \*callback\_context) 

Function signature for the callback to get the height of the separator at a given index.

#### Parameters
 menu\_layer

The [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) for which the data is requested

 cell\_index

The [MenuIndex](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuIndex) for which the cell height is requested

 callback\_context

The callback context

#### Returns

The height of the separator at the given [MenuIndex](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuIndex)

#### See Also
[menu\_layer\_set\_callbacks()](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_layer_set_callbacks)  
[MenuLayerCallbacks](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuLayerCallbacks)

 typedef void(\* MenuLayerDrawRowCallback)(GContext \*ctx, const Layer \*cell\_layer, MenuIndex \*cell\_index, void \*callback\_context) 

Function signature for the callback to render the menu cell at a given [MenuIndex](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuIndex).

##### Note

The `cell_layer` argument is provided to make it easy to re-use an `.update_proc` implementation in this callback. Only the bounds and frame of the `cell_layer` are actually valid and other properties should be ignored.

#### Parameters
 ctx

The destination graphics context to draw into

 cell\_layer

The cell's layer, containing the geometry of the cell

 cell\_index

The [MenuIndex](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuIndex) of the cell that needs to be drawn

 callback\_context

The callback context

#### See Also
[menu\_layer\_set\_callbacks()](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_layer_set_callbacks)  
[MenuLayerCallbacks](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuLayerCallbacks)

 typedef void(\* MenuLayerDrawHeaderCallback)(GContext \*ctx, const Layer \*cell\_layer, uint16\_t section\_index, void \*callback\_context) 

Function signature for the callback to render the section header at a given section index.

##### Note

The `cell_layer` argument is provided to make it easy to re-use an `.update_proc` implementation in this callback. Only the bounds and frame of the `cell_layer` are actually valid and other properties should be ignored.

#### Parameters
 ctx

The destination graphics context to draw into

 cell\_layer

The header cell's layer, containing the geometry of the header cell

 section\_index

The section index of the section header that needs to be drawn

 callback\_context

The callback context

#### See Also
[menu\_layer\_set\_callbacks()](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_layer_set_callbacks)  
[MenuLayerCallbacks](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuLayerCallbacks)

 typedef void(\* MenuLayerDrawSeparatorCallback)(GContext \*ctx, const Layer \*cell\_layer, MenuIndex \*cell\_index, void \*callback\_context) 

Function signature for the callback to render the separator at a given [MenuIndex](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuIndex).

##### Note

The `cell_layer` argument is provided to make it easy to re-use an `.update_proc` implementation in this callback. Only the bounds and frame of the `cell_layer` are actually valid and other properties should be ignored.

#### Parameters
 ctx

The destination graphics context to draw into

 cell\_layer

The cell's layer, containing the geometry of the cell

 cell\_index

The [MenuIndex](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuIndex) of the separator that needs to be drawn

 callback\_context

The callback context

#### See Also
[menu\_layer\_set\_callbacks()](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_layer_set_callbacks)  
[MenuLayerCallbacks](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuLayerCallbacks)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

 typedef void(\* MenuLayerSelectCallback)(struct MenuLayer \*menu\_layer, MenuIndex \*cell\_index, void \*callback\_context) 

Function signature for the callback to handle the event that a user hits the SELECT button.

#### Parameters
 menu\_layer

The [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) for which the selection event occured

 cell\_index

The [MenuIndex](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuIndex) of the cell that is selected

 callback\_context

The callback context

#### See Also
[menu\_layer\_set\_callbacks()](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_layer_set_callbacks)  
[MenuLayerCallbacks](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuLayerCallbacks)

 typedef void(\* MenuLayerSelectCallback)(struct MenuLayer \*menu\_layer, MenuIndex \*cell\_index, void \*callback\_context) 

Function signature for the callback to handle the event that a user hits the SELECT button.

#### Parameters
 menu\_layer

The [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) for which the selection event occured

 cell\_index

The [MenuIndex](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuIndex) of the cell that is selected

 callback\_context

The callback context

#### See Also
[menu\_layer\_set\_callbacks()](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_layer_set_callbacks)  
[MenuLayerCallbacks](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuLayerCallbacks)

 typedef void(\* MenuLayerSelectCallback)(struct MenuLayer \*menu\_layer, MenuIndex \*cell\_index, void \*callback\_context) 

Function signature for the callback to handle the event that a user hits the SELECT button.

#### Parameters
 menu\_layer

The [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) for which the selection event occurred

 cell\_index

The [MenuIndex](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuIndex) of the cell that is selected

 callback\_context

The callback context

#### See Also
[menu\_layer\_set\_callbacks()](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_layer_set_callbacks)  
[MenuLayerCallbacks](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuLayerCallbacks)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

 typedef void(\* MenuLayerSelectionChangedCallback)(struct MenuLayer \*menu\_layer, MenuIndex new\_index, MenuIndex old\_index, void \*callback\_context) 

Function signature for the callback to handle a change in the current selected item in the menu.

#### Parameters
 menu\_layer

The [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) for which the selection event occured

 new\_index

The [MenuIndex](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuIndex) of the new item that is selected now

 old\_index

The [MenuIndex](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuIndex) of the old item that was selected before

 callback\_context

The callback context

#### See Also
[menu\_layer\_set\_callbacks()](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_layer_set_callbacks)  
[MenuLayerCallbacks](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuLayerCallbacks)

 typedef void(\* MenuLayerSelectionChangedCallback)(struct MenuLayer \*menu\_layer, MenuIndex new\_index, MenuIndex old\_index, void \*callback\_context) 

Function signature for the callback to handle a change in the current selected item in the menu.

#### Parameters
 menu\_layer

The [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) for which the selection event occured

 new\_index

The [MenuIndex](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuIndex) of the new item that is selected now

 old\_index

The [MenuIndex](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuIndex) of the old item that was selected before

 callback\_context

The callback context

#### See Also
[menu\_layer\_set\_callbacks()](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_layer_set_callbacks)  
[MenuLayerCallbacks](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuLayerCallbacks)

 typedef void(\* MenuLayerSelectionChangedCallback)(struct MenuLayer \*menu\_layer, MenuIndex new\_index, MenuIndex old\_index, void \*callback\_context) 

Function signature for the callback to handle a change in the current selected item in the menu.

#### Parameters
 menu\_layer

The [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) for which the selection event occurred

 new\_index

The [MenuIndex](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuIndex) of the new item that is selected now

 old\_index

The [MenuIndex](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuIndex) of the old item that was selected before

 callback\_context

The callback context

#### See Also
[menu\_layer\_set\_callbacks()](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_layer_set_callbacks)  
[MenuLayerCallbacks](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuLayerCallbacks)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

 typedef void(\* MenuLayerSelectionWillChangeCallback)(struct MenuLayer \*menu\_layer, MenuIndex \*new\_index, MenuIndex old\_index, void \*callback\_context) 

Function signature for the callback which allows or changes selection behavior of the menu. In order to change the cell that should be selected, modify the passed in new\_index. Preventing the selection from changing, new\_index can be assigned the value of old\_index.

##### Note

[menu\_layer\_set\_selected\_index](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_layer_set_selected_index) will not trigger this callback when the selection changes, but [menu\_layer\_set\_selected\_next](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_layer_set_selected_next) will.

#### Parameters
 menu\_layer

The [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) for which the selection event that occured

 new\_index

Pointer to the index that the MenuLayer is going to change selection to.

 old\_index

The index that is being unselected.

 callback\_context

The callback context

 typedef void(\* MenuLayerSelectionWillChangeCallback)(struct MenuLayer \*menu\_layer, MenuIndex \*new\_index, MenuIndex old\_index, void \*callback\_context) 

Function signature for the callback which allows or changes selection behavior of the menu. In order to change the cell that should be selected, modify the passed in new\_index. Preventing the selection from changing, new\_index can be assigned the value of old\_index.

##### Note

[menu\_layer\_set\_selected\_index](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_layer_set_selected_index) will not trigger this callback when the selection changes, but [menu\_layer\_set\_selected\_next](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_layer_set_selected_next) will.

#### Parameters
 menu\_layer

The [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) for which the selection event that occured

 new\_index

Pointer to the index that the MenuLayer is going to change selection to.

 old\_index

The index that is being unselected.

 callback\_context

The callback context

 typedef void(\* MenuLayerSelectionWillChangeCallback)(struct MenuLayer \*menu\_layer, MenuIndex \*new\_index, MenuIndex old\_index, void \*callback\_context) 

Function signature for the callback which allows or changes selection behavior of the menu. In order to change the cell that should be selected, modify the passed in new\_index. Preventing the selection from changing, new\_index can be assigned the value of old\_index.

##### Note

[menu\_layer\_set\_selected\_index](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_layer_set_selected_index) will not trigger this callback when the selection changes, but [menu\_layer\_set\_selected\_next](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_layer_set_selected_next) will.

#### Parameters
 menu\_layer

The [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) for which the selection event that occurred

 new\_index

Pointer to the index that the MenuLayer is going to change selection to.

 old\_index

The index that is being unselected.

 callback\_context

The callback context

 typedef void(\* MenuLayerDrawBackgroundCallback)(GContext \*ctx, const Layer \*bg\_layer, bool highlight, void \*callback\_context) 

Function signature for the callback which draws the menu's background. The background is underneath the cells of the menu, and is visible in the padding below the bottom cell, or if a cell's background color is set to GColorClear.

#### Parameters
 ctx

The destination graphics context to draw into.

 bg\_layer

The background's layer, containing the geometry of the background.

 highlight

Whether this should be rendered as highlighted or not. Highlight style should match the highlight style of cells, since this color can be used for animating selection.

## Macro Definition Documentation

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define MENU\_CELL\_BASIC\_HEADER\_HEIGHT ((const int16\_t) 16)

Default section header height in pixels.

#define MENU\_CELL\_BASIC\_HEADER\_HEIGHT ((const int16\_t) 16)

Default section header height in pixels.

#define MENU\_CELL\_BASIC\_HEADER\_HEIGHT ((const int16\_t)16)

Default section header height in pixels.

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define MENU\_INDEX\_NOT\_FOUND ((const [uint16\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint16_t)) ~0)

#define MENU\_INDEX\_NOT\_FOUND ((const [uint16\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint16_t)) ~0)

#define MENU\_INDEX\_NOT\_FOUND ((const [uint16\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint16_t))~0)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define MenuIndex ( section, row)

Macro to create a [MenuIndex](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuIndex).

#define MenuIndex ( section, row)

Macro to create a [MenuIndex](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuIndex).

#define MenuIndex ( section, row)

Macro to create a [MenuIndex](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuIndex).

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define MENU\_CELL\_ROUND\_FOCUSED\_SHORT\_CELL\_HEIGHT ((const int16\_t) 68)

Constant value representing [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) short cell height when this item is the selected item on a round display.

#define MENU\_CELL\_ROUND\_FOCUSED\_SHORT\_CELL\_HEIGHT ((const int16\_t) 68)

Constant value representing [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) short cell height when this item is the selected item on a round display.

#define MENU\_CELL\_ROUND\_FOCUSED\_SHORT\_CELL\_HEIGHT ((const int16\_t)68)

Constant value representing [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) short cell height when this item is the selected item on a round display.

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define MENU\_CELL\_ROUND\_UNFOCUSED\_SHORT\_CELL\_HEIGHT ((const int16\_t) 24)

Constant value representing [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) short cell height when this item is not the selected item on a round display.

#define MENU\_CELL\_ROUND\_UNFOCUSED\_SHORT\_CELL\_HEIGHT ((const int16\_t) 24)

Constant value representing [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) short cell height when this item is not the selected item on a round display.

#define MENU\_CELL\_ROUND\_UNFOCUSED\_SHORT\_CELL\_HEIGHT ((const int16\_t)24)

Constant value representing [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) short cell height when this item is not the selected item on a round display.

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define MENU\_CELL\_ROUND\_FOCUSED\_TALL\_CELL\_HEIGHT ((const int16\_t) 84)

Constant value representing [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) tall cell height when this item is the selected item on a round display.

#define MENU\_CELL\_ROUND\_FOCUSED\_TALL\_CELL\_HEIGHT ((const int16\_t) 84)

Constant value representing [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) tall cell height when this item is the selected item on a round display.

#define MENU\_CELL\_ROUND\_FOCUSED\_TALL\_CELL\_HEIGHT ((const int16\_t)84)

Constant value representing [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) tall cell height when this item is the selected item on a round display.

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define MENU\_CELL\_ROUND\_UNFOCUSED\_TALL\_CELL\_HEIGHT ((const int16\_t) 32)

Constant value representing [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) tall cell height when this item is not the selected item on a round display.

#define MENU\_CELL\_ROUND\_UNFOCUSED\_TALL\_CELL\_HEIGHT ((const int16\_t) 32)

Constant value representing [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) tall cell height when this item is not the selected item on a round display.

#define MENU\_CELL\_ROUND\_UNFOCUSED\_TALL\_CELL\_HEIGHT ((const int16\_t)32)

Constant value representing [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) tall cell height when this item is not the selected item on a round display.


---


---

# NumberWindow

Source: https://developer.repebble.com/docs/c/User_Interface/Window/NumberWindow/

A ready-made Window prompting the user to pick a number

![](https://developer.repebble.com/assets/images/docs/c/aplite/number_window.png) ![](https://developer.repebble.com/assets/images/docs/c/aplite/number_window.png) ![](https://developer.repebble.com/assets/images/docs/c/aplite/number_window.png) ![](https://developer.repebble.com/assets/images/docs/c/aplite/number_window.png) ![](https://developer.repebble.com/assets/images/docs/c/aplite/number_window.png)

## Function Documentation

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

NumberWindow \* number\_window\_create(const char \* label, [NumberWindowCallbacks](https://developer.repebble.com/docs/c/User_Interface/Window/NumberWindow.md#NumberWindowCallbacks) callbacks, void \* callback\_context)

Creates a new NumberWindow on the heap and initalizes it with the default values.

##### Note

The number window is not pushed to the window stack. Use [window\_stack\_push()](https://developer.repebble.com/docs/c/User_Interface/Window_Stack.md#window_stack_push) to do this.

#### Parameters
 label

The title or prompt to display in the NumberWindow. Must be long-lived and cannot be stack-allocated.

 callbacks

The callbacks

 callback\_context

Pointer to application specific data that is passed

#### Returns

A pointer to the NumberWindow. `NULL` if the NumberWindow could not be created

NumberWindow \* number\_window\_create(const char \* label, [NumberWindowCallbacks](https://developer.repebble.com/docs/c/User_Interface/Window/NumberWindow.md#NumberWindowCallbacks) callbacks, void \* callback\_context)

Creates a new NumberWindow on the heap and initalizes it with the default values.

##### Note

The number window is not pushed to the window stack. Use [window\_stack\_push()](https://developer.repebble.com/docs/c/User_Interface/Window_Stack.md#window_stack_push) to do this.

#### Parameters
 label

The title or prompt to display in the NumberWindow. Must be long-lived and cannot be stack-allocated.

 callbacks

The callbacks

 callback\_context

Pointer to application specific data that is passed

#### Returns

A pointer to the NumberWindow. `NULL` if the NumberWindow could not be created

NumberWindow \* number\_window\_create(const char \* label, [NumberWindowCallbacks](https://developer.repebble.com/docs/c/User_Interface/Window/NumberWindow.md#NumberWindowCallbacks) callbacks, void \* callback\_context)

Creates a new NumberWindow on the heap and initializes it with the default values.

##### Note

The number window is not pushed to the window stack. Use [window\_stack\_push()](https://developer.repebble.com/docs/c/User_Interface/Window_Stack.md#window_stack_push) to do this.

#### Parameters
 label

The title or prompt to display in the NumberWindow. Must be long-lived and cannot be stack-allocated.

 callbacks

The callbacks

 callback\_context

Pointer to application specific data that is passed

#### Returns

A pointer to the NumberWindow. `NULL` if the NumberWindow could not be created

void number\_window\_destroy(NumberWindow \* number\_window)

Destroys a NumberWindow previously created by number\_window\_create.

void number\_window\_set\_label(NumberWindow \* numberwindow, const char \* label)

Sets the text of the title or prompt label.

#### Parameters
 numberwindow

Pointer to the NumberWindow for which to set the label text

 label

The new label text. Must be long-lived and cannot be stack-allocated.

void number\_window\_set\_max(NumberWindow \* numberwindow, int32\_t max)

Sets the maximum value this field can hold.

#### Parameters
 numberwindow

Pointer to the NumberWindow for which to set the maximum value

 max

The maximum value

void number\_window\_set\_min(NumberWindow \* numberwindow, int32\_t min)

Sets the minimum value this field can hold.

#### Parameters
 numberwindow

Pointer to the NumberWindow for which to set the minimum value

 min

The minimum value

void number\_window\_set\_value(NumberWindow \* numberwindow, int32\_t value)

Sets the current value of the field.

#### Parameters
 numberwindow

Pointer to the NumberWindow for which to set the current value

 value

The new current value

void number\_window\_set\_step\_size(NumberWindow \* numberwindow, int32\_t step)

Sets the amount by which to increment/decrement by on a button click.

#### Parameters
 numberwindow

Pointer to the NumberWindow for which to set the step increment

 step

The new step increment

int32\_t number\_window\_get\_value(const NumberWindow \* numberwindow)

Gets the current value.

#### Parameters
 numberwindow

Pointer to the NumberWindow for which to get the current value

#### Returns

The current value

Window \* number\_window\_get\_window(NumberWindow \* numberwindow)

Gets the "root" Window of the number window.

#### Parameters
 numberwindow

Pointer to the NumberWindow for which to get the "root" Window

#### Returns

The "root" Window of the number window.

## Data Structure Documentation

struct NumberWindowCallbacks

Data structure containing all the callbacks for a NumberWindow.

#### Data Fields
[NumberWindowCallback](https://developer.repebble.com/docs/c/User_Interface/Window/NumberWindow.md#NumberWindowCallback) incremented

Callback that gets called as the value is incremented. Optional, leave `NULL` if unused.

[NumberWindowCallback](https://developer.repebble.com/docs/c/User_Interface/Window/NumberWindow.md#NumberWindowCallback) decremented

Callback that gets called as the value is decremented. Optional, leave `NULL` if unused.

[NumberWindowCallback](https://developer.repebble.com/docs/c/User_Interface/Window/NumberWindow.md#NumberWindowCallback) selected

Callback that gets called as the value is confirmed, in other words the SELECT button is clicked. Optional, leave `NULL` if unused.

## Typedef Documentation

 typedef struct NumberWindow NumberWindow

 typedef void(\* NumberWindowCallback)(struct NumberWindow \*number\_window, void \*context) 

Function signature for NumberWindow callbacks.


---


---

# PropertyAnimation

Source: https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation/

A PropertyAnimation animates the value of a "property" of a "subject" over time.

### Animating a Layer's frame property

Currently there is only one specific type of property animation offered off-the-shelf, namely one to change the frame (property) of a layer (subject), see [property\_animation\_create\_layer\_frame()](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#property_animation_create_layer_frame).

### Implementing a custom PropertyAnimation

It is fairly simple to create your own variant of a PropertyAnimation.

Please refer to

[User Interface Layers chapter in the Pebble Developer Guides](https://developer.repebble.com/guides/user-interfaces/layers.md)
 (chapter "Property Animations") for a conceptual overview of the animation framework and make sure you understand the underlying [Animation](https://developer.repebble.com/docs/c/User_Interface/Animation.md), in case you are not familiar with it, before trying to implement a variation on PropertyAnimation. 

To implement a custom property animation, use [property\_animation\_create()](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#property_animation_create) and provide a function pointers to the accessors (getter and setter) and setup, update and teardown callbacks in the implementation argument. Note that the type of property to animate with [PropertyAnimation](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md) is limited to int16\_t, [GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) or [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect).

For each of these types, there are implementations provided for the necessary `.update` handler of the animation: see [property\_animation\_update\_int16()](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#property_animation_update_int16), [property\_animation\_update\_gpoint()](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#property_animation_update_gpoint) and [property\_animation\_update\_grect()](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#property_animation_update_grect). These update functions expect the `.accessors` to conform to the following interface: Any getter needs to have the following function signature: ` __type__ getter(void *subject);` Any setter needs to have to following function signature: `void setter(void *subject, __type__ value);` See [Int16Getter](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#Int16Getter), [Int16Setter](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#Int16Setter), [GPointGetter](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#GPointGetter), [GPointSetter](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#GPointSetter), [GRectGetter](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#GRectGetter), [GRectSetter](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#GRectSetter) for the typedefs that accompany the update fuctions.

```
static const PropertyAnimationImplementation my\_implementation = {.base = {// using the "stock" update callback:.update = (AnimationUpdateImplementation) property\_animation\_update\_gpoint,},.accessors = {// my accessors that get/set a GPoint from/onto my subject:.setter = { .gpoint = my\_layer\_set\_corner\_point, },.getter = { .gpoint = (const GPointGetter) my\_layer\_get\_corner\_point, },},};static PropertyAnimation\* s\_my\_animation\_ptr = NULL;static GPoint s\_to\_point = GPointZero;...// Use NULL as 'from' value, this will make the animation framework call the getter// to get the current value of the property and use that as the 'from' value:s\_my\_animation\_ptr = property\_animation\_create(&my\_implementation, my\_layer, NULL, &s\_to\_point);animation\_schedule(property\_animation\_get\_animation(s\_my\_animation\_ptr));
```

## Function Documentation

PropertyAnimation \* property\_animation\_create\_layer\_frame(struct Layer \* layer, [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) \* from\_frame, [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) \* to\_frame)

Convenience function to create and initialize a property animation that animates the frame of a Layer. It sets up the PropertyAnimation to use [layer\_set\_frame()](https://developer.repebble.com/docs/c/User_Interface/Layers.md#layer_set_frame) and [layer\_get\_frame()](https://developer.repebble.com/docs/c/User_Interface/Layers.md#layer_get_frame) as accessors and uses the `layer` parameter as the subject for the animation. The same defaults are used as with [animation\_create()](https://developer.repebble.com/docs/c/User_Interface/Animation.md#animation_create).

##### Note

Pass in `NULL` as one of the frame arguments to have it set automatically to the layer's current frame. This will result in a call to [layer\_get\_frame()](https://developer.repebble.com/docs/c/User_Interface/Layers.md#layer_get_frame) to get the current frame of the layer.

#### Parameters
 layer

the layer that will be animated

 from\_frame

the frame that the layer should animate from

 to\_frame

the frame that the layer should animate to

#### Returns

A handle to the property animation. `NULL` if animation could not be created

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

PropertyAnimation \* property\_animation\_create\_bounds\_origin(struct Layer \* layer, [GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) \* from, [GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) \* to)

Convenience function to create and initialize a property animation that animates the bound's origin of a Layer. It sets up the PropertyAnimation to use [layer\_set\_bounds()](https://developer.repebble.com/docs/c/User_Interface/Layers.md#layer_set_bounds) and [layer\_get\_bounds()](https://developer.repebble.com/docs/c/User_Interface/Layers.md#layer_get_bounds) as accessors and uses the `layer` parameter as the subject for the animation. The same defaults are used as with [animation\_create()](https://developer.repebble.com/docs/c/User_Interface/Animation.md#animation_create).

#### Parameters
 layer

the layer that will be animated

 from\_origin

the origin that the bounds should animate from

 to\_origin

the origin that the layer should animate to

#### Returns

A handle to the property animation. `NULL` if animation could not be created

PropertyAnimation \* property\_animation\_create\_bounds\_origin(struct Layer \* layer, [GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) \* from, [GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) \* to)

Convenience function to create and initialize a property animation that animates the bound's origin of a Layer. It sets up the PropertyAnimation to use [layer\_set\_bounds()](https://developer.repebble.com/docs/c/User_Interface/Layers.md#layer_set_bounds) and [layer\_get\_bounds()](https://developer.repebble.com/docs/c/User_Interface/Layers.md#layer_get_bounds) as accessors and uses the `layer` parameter as the subject for the animation. The same defaults are used as with [animation\_create()](https://developer.repebble.com/docs/c/User_Interface/Animation.md#animation_create).

#### Parameters
 layer

the layer that will be animated

 from\_origin

the origin that the bounds should animate from

 to\_origin

the origin that the layer should animate to

#### Returns

A handle to the property animation. `NULL` if animation could not be created

PropertyAnimation \* property\_animation\_create\_bounds\_origin(struct Layer \* layer, [GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) \* from, [GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) \* to)

Convenience function to create and initialize a property animation that animates the bound's origin of a Layer. It sets up the PropertyAnimation to use [layer\_set\_bounds()](https://developer.repebble.com/docs/c/User_Interface/Layers.md#layer_set_bounds) and [layer\_get\_bounds()](https://developer.repebble.com/docs/c/User_Interface/Layers.md#layer_get_bounds) as accessors and uses the `layer` parameter as the subject for the animation. The same defaults are used as with [animation\_create()](https://developer.repebble.com/docs/c/User_Interface/Animation.md#animation_create).

#### Parameters
 layer

the layer that will be animated

 from

the origin that the bounds should animate from

 to

the origin that the layer should animate to

#### Returns

A handle to the property animation. `NULL` if animation could not be created

PropertyAnimation \* property\_animation\_create(const [PropertyAnimationImplementation](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#PropertyAnimationImplementation) \* implementation, void \* subject, void \* from\_value, void \* to\_value)

Creates a new PropertyAnimation on the heap and and initializes it with the specified values. The same defaults are used as with [animation\_create()](https://developer.repebble.com/docs/c/User_Interface/Animation.md#animation_create). If the `from_value` or the `to_value` is `NULL`, the getter accessor will be called to get the current value of the property and be used instead.

##### Note

Pass in `NULL` as one of the value arguments to have it set automatically to the subject's current property value, as returned by the getter function. Also note that passing in `NULL` for both `from_value` and `to_value`, will result in the animation having the same from- and to- values, effectively not doing anything.

#### Parameters
 implementation

Pointer to the implementation of the animation. In most cases, it makes sense to pass in a `static const` struct pointer.

 subject

Pointer to the "subject" being animated. This will be passed in when the getter/ setter accessors are called, see [PropertyAnimationAccessors](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#PropertyAnimationAccessors), [GPointSetter](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#GPointSetter), and friends. The value of this pointer will be copied into the `.subject` field of the PropertyAnimation struct.

 from\_value

Pointer to the value that the subject should animate from

 to\_value

Pointer to the value that the subject should animate to

#### Returns

A handle to the property animation. `NULL` if animation could not be created

void property\_animation\_destroy(PropertyAnimation \* property\_animation)

Destroy a property animation allocated by [property\_animation\_create()](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#property_animation_create) or relatives.

#### Parameters
 property\_animation

the return value from property\_animation\_create

void property\_animation\_update\_int16(PropertyAnimation \* property\_animation, const [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) distance\_normalized)

Default update callback for a property animations to update a property of type int16\_t. Assign this function to the `.base.update` callback field of your [PropertyAnimationImplementation](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#PropertyAnimationImplementation), in combination with a `.getter` and `.setter` accessors of types [Int16Getter](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#Int16Getter) and [Int16Setter](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#Int16Setter). The implementation of this function will calculate the next value of the animation and call the setter to set the new value upon the subject.

##### Note

This function is not supposed to be called "manually", but will be called automatically when the animation is being run.

#### Parameters
 property\_animation

The property animation for which the update is requested.

 distance\_normalized

The current normalized distance. See [AnimationUpdateImplementation](https://developer.repebble.com/docs/c/User_Interface/Animation.md#AnimationUpdateImplementation)

void property\_animation\_update\_uint32(PropertyAnimation \* property\_animation, const [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) distance\_normalized)

Default update callback for a property animations to update a property of type [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t). Assign this function to the `.base.update` callback field of your [PropertyAnimationImplementation](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#PropertyAnimationImplementation), in combination with a `.getter` and `.setter` accessors of types [UInt32Getter](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#UInt32Getter) and [UInt32Setter](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#UInt32Setter). The implementation of this function will calculate the next value of the animation and call the setter to set the new value upon the subject.

##### Note

This function is not supposed to be called "manually", but will be called automatically when the animation is being run.

#### Parameters
 property\_animation

The property animation for which the update is requested.

 distance\_normalized

The current normalized distance. See [AnimationUpdateImplementation](https://developer.repebble.com/docs/c/User_Interface/Animation.md#AnimationUpdateImplementation)

void property\_animation\_update\_gpoint(PropertyAnimation \* property\_animation, const [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) distance\_normalized)

Default update callback for a property animations to update a property of type [GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint). Assign this function to the `.base.update` callback field of your [PropertyAnimationImplementation](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#PropertyAnimationImplementation), in combination with a `.getter` and `.setter` accessors of types [GPointGetter](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#GPointGetter) and [GPointSetter](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#GPointSetter). The implementation of this function will calculate the next point of the animation and call the setter to set the new point upon the subject.

##### Note

This function is not supposed to be called "manually", but will be called automatically when the animation is being run.

#### Parameters
 property\_animation

The property animation for which the update is requested.

 distance\_normalized

The current normalized distance. See [AnimationUpdateImplementation](https://developer.repebble.com/docs/c/User_Interface/Animation.md#AnimationUpdateImplementation)

void property\_animation\_update\_grect(PropertyAnimation \* property\_animation, const [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) distance\_normalized)

Default update callback for a property animations to update a property of type [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect). Assign this function to the `.base.update` callback field of your [PropertyAnimationImplementation](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#PropertyAnimationImplementation), in combination with a `.getter` and `.setter` accessors of types [GRectGetter](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#GRectGetter) and [GRectSetter](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#GRectSetter). The implementation of this function will calculate the next rectangle of the animation and call the setter to set the new rectangle upon the subject.

##### Note

This function is not supposed to be called "manually", but will be called automatically when the animation is being run.

#### Parameters
 property\_animation

The property animation for which the update is requested.

 distance\_normalized

The current normalized distance. See [AnimationUpdateImplementation](https://developer.repebble.com/docs/c/User_Interface/Animation.md#AnimationUpdateImplementation)

void property\_animation\_update\_gcolor8(PropertyAnimation \* property\_animation, const [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) distance\_normalized)

Default update callback for a property animations to update a property of type GColor8. Assign this function to the `.base.update` callback field of your [PropertyAnimationImplementation](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#PropertyAnimationImplementation), in combination with a `.getter` and `.setter` accessors of types [GColor8Getter](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#GColor8Getter) and [GColor8Setter](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#GColor8Setter). The implementation of this function will calculate the next rectangle of the animation and call the setter to set the new value upon the subject.

##### Note

This function is not supposed to be called "manually", but will be called automatically when the animation is being run.

#### Parameters
 property\_animation

The property animation for which the update is requested.

 distance\_normalized

The current normalized distance. See [AnimationUpdateImplementation](https://developer.repebble.com/docs/c/User_Interface/Animation.md#AnimationUpdateImplementation)

Animation \* property\_animation\_get\_animation(PropertyAnimation \* property\_animation)

Convenience function to retrieve an animation instance from a property animation instance.

#### Parameters
 property\_animation

The property animation

#### Returns

The [Animation](https://developer.repebble.com/docs/c/User_Interface/Animation.md) within this PropertyAnimation

bool property\_animation\_subject(PropertyAnimation \* property\_animation, void \*\* subject, bool set)

Helper function used by the property\_animation\_get|set\_subject macros.

#### Parameters
 property\_animation

Handle to the property animation

 subject

The subject to get or set.

 set

true to set new subject, false to retrieve existing value

#### Returns

true if successful, false on failure (usually a bad animation\_h)

bool property\_animation\_from(PropertyAnimation \* property\_animation, void \* from, [size\_t](https://developer.repebble.com/docs/c/Standard_C/Memory.md#size_t) size, bool set)

Helper function used by the property\_animation\_get|set\_from\_.\* macros.

#### Parameters
 property\_animation

Handle to the property animation

 from

Pointer to the value

 size

Size of the from value

 set

true to set new value, false to retrieve existing one

#### Returns

true if successful, false on failure (usually a bad animation\_h)

bool property\_animation\_to(PropertyAnimation \* property\_animation, void \* to, [size\_t](https://developer.repebble.com/docs/c/Standard_C/Memory.md#size_t) size, bool set)

Helper function used by the property\_animation\_get|set\_to\_.\* macros.

#### Parameters
 property\_animation

handle to the property animation

 to

Pointer to the value

 size

Size of the to value

 set

true to set new value, false to retrieve existing one

#### Returns

true if successful, false on failure (usually a bad animation\_h)

## Data Structure Documentation

struct PropertyAnimationAccessors

Data structure containing the setter and getter function pointers that the property animation should use. The specified setter function will be used by the animation's update callback.   
 Based on the type of the property (int16\_t, [GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) or [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect)), the accompanying update callback should be used, see [property\_animation\_update\_int16()](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#property_animation_update_int16), [property\_animation\_update\_gpoint()](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#property_animation_update_gpoint) and [property\_animation\_update\_grect()](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#property_animation_update_grect).   
 The getter function is used when the animation is initialized, to assign the current value of the subject's property as "from" or "to" value, see [property\_animation\_create()](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#property_animation_create).

#### Data Fields
union [PropertyAnimationAccessors](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#PropertyAnimationAccessors) setter

Function pointer to the implementation of the function that **sets** the updated property value. This function will be called repeatedly for each animation frame.

union [PropertyAnimationAccessors](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#PropertyAnimationAccessors) getter

Function pointer to the implementation of the function that **gets** the current property value. This function will be called during [property\_animation\_create()](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#property_animation_create), to get the current property value, in case the `from_value` or `to_value` argument is `NULL`.

struct PropertyAnimationImplementation

Data structure containing a collection of function pointers that form the implementation of the property animation. See the code example at the top ([PropertyAnimation](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md)).

#### Data Fields
[AnimationImplementation](https://developer.repebble.com/docs/c/User_Interface/Animation.md#AnimationImplementation) base

The "inherited" fields from the Animation "base class".

[PropertyAnimationAccessors](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#PropertyAnimationAccessors) accessors

The accessors to set/get the property to be animated.

## Typedef Documentation

 typedef struct PropertyAnimation PropertyAnimation

 typedef [GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) GPointReturn

Work-around for function pointer return type [GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) to avoid tripping the pre-processor to use the equally named [GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) define.

 typedef [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) GRectReturn

Work-around for function pointer return type [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) to avoid tripping the pre-processor to use the equally named [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) define.

 typedef void(\* Int16Setter)(void \*subject, int16\_t int16) 

Function signature of a setter function to set a property of type int16\_t onto the subject.

#### See Also
[property\_animation\_update\_int16()](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#property_animation_update_int16)  
[PropertyAnimationAccessors](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#PropertyAnimationAccessors)

 typedef int16\_t(\* Int16Getter)(void \*subject) 

Function signature of a getter function to get the current property of type int16\_t of the subject.

#### See Also
[property\_animation\_create()](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#property_animation_create)  
[PropertyAnimationAccessors](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#PropertyAnimationAccessors)

 typedef void(\* UInt32Setter)(void \*subject, uint32\_t uint32) 

Function signature of a setter function to set a property of type [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) onto the subject.

#### See Also
[property\_animation\_update\_int16()](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#property_animation_update_int16)  
[PropertyAnimationAccessors](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#PropertyAnimationAccessors)

 typedef [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t)(\* UInt32Getter)(void \*subject) 

Function signature of a getter function to get the current property of type [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) of the subject.

#### See Also
[property\_animation\_create()](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#property_animation_create)  
[PropertyAnimationAccessors](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#PropertyAnimationAccessors)

 typedef void(\* GPointSetter)(void \*subject, GPoint gpoint) 

Function signature of a setter function to set a property of type [GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) onto the subject.

#### See Also
[property\_animation\_update\_gpoint()](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#property_animation_update_gpoint)  
[PropertyAnimationAccessors](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#PropertyAnimationAccessors)

 typedef [GPointReturn](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#GPointReturn)(\* GPointGetter)(void \*subject) 

Function signature of a getter function to get the current property of type [GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) of the subject.

#### See Also
[property\_animation\_create()](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#property_animation_create)  
[PropertyAnimationAccessors](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#PropertyAnimationAccessors)

 typedef void(\* GRectSetter)(void \*subject, GRect grect) 

Function signature of a setter function to set a property of type [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) onto the subject.

#### See Also
[property\_animation\_update\_grect()](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#property_animation_update_grect)  
[PropertyAnimationAccessors](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#PropertyAnimationAccessors)

 typedef [GRectReturn](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#GRectReturn)(\* GRectGetter)(void \*subject) 

Function signature of a getter function to get the current property of type [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) of the subject.

#### See Also
[property\_animation\_create()](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#property_animation_create)  
[PropertyAnimationAccessors](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#PropertyAnimationAccessors)

 typedef void(\* GColor8Setter)(void \*subject, GColor8 gcolor) 

Function signature of a setter function to set a property of type GColor8 onto the subject.

#### See Also
[property\_animation\_update\_gcolor8()](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#property_animation_update_gcolor8)  
[PropertyAnimationAccessors](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#PropertyAnimationAccessors)

 typedef GColor8(\* GColor8Getter)(void \*subject) 

Function signature of a getter function to get the current property of type GColor8 of the subject.

#### See Also
[property\_animation\_create()](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#property_animation_create)  
[PropertyAnimationAccessors](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#PropertyAnimationAccessors)

## Macro Definition Documentation

#define property\_animation\_clone ( property\_animation)

Convenience function to clone a property animation instance.

#### Parameters
 property\_animation

The property animation

#### Returns

A clone of the original Animation

#define property\_animation\_get\_from\_grect ( property\_animation, value\_ptr)

Convenience function to retrieve the 'from' [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) value from property animation handle.

#### Parameters
 property\_animation

The PropertyAnimation to be accessed

 value\_ptr

The value will be retrieved into this pointer

#### Returns

true on success, false on failure

#define property\_animation\_set\_from\_grect ( property\_animation, value\_ptr)

Convenience function to set the 'from' [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) value of property animation handle.

#### Parameters
 property\_animation

The PropertyAnimation to be accessed

 value\_ptr

Pointer to the new value

#### Returns

true on success, false on failure

#define property\_animation\_get\_from\_gpoint ( property\_animation, value\_ptr)

Convenience function to retrieve the 'from' [GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) value from property animation handle.

#### Parameters
 property\_animation

The PropertyAnimation to be accessed

 value\_ptr

The value will be retrieved into this pointer

#### Returns

true on success, false on failure

#define property\_animation\_set\_from\_gpoint ( property\_animation, value\_ptr)

Convenience function to set the 'from' [GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) value of property animation handle.

#### Parameters
 property\_animation

The PropertyAnimation to be accessed

 value\_ptr

Pointer to the new value

#### Returns

true on success, false on failure

#define property\_animation\_get\_from\_int16 ( property\_animation, value\_ptr)

Convenience function to retrieve the 'from' int16\_t value from property animation handle.

#### Parameters
 property\_animation

The PropertyAnimation to be accessed

 value\_ptr

The value will be retrieved into this pointer

#### Returns

true on success, false on failure

#define property\_animation\_set\_from\_int16 ( property\_animation, value\_ptr)

Convenience function to set the 'from' int16\_t value of property animation handle.

#### Parameters
 property\_animation

The PropertyAnimation to be accessed

 value\_ptr

Pointer to the new value

#### Returns

true on success, false on failure

#define property\_animation\_get\_to\_grect ( property\_animation, value\_ptr)

Convenience function to retrieve the 'to' [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) value from property animation handle.

#### Parameters
 property\_animation

The PropertyAnimation to be accessed

 value\_ptr

The value will be retrieved into this pointer

#### Returns

true on success, false on failure

#define property\_animation\_set\_to\_grect ( property\_animation, value\_ptr)

Convenience function to set the 'to' [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) value of property animation handle.

#### Parameters
 property\_animation

The PropertyAnimation to be accessed

 value\_ptr

Pointer to the new value

#### Returns

true on success, false on failure

#define property\_animation\_get\_to\_gpoint ( property\_animation, value\_ptr)

Convenience function to retrieve the 'to' [GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) value from property animation handle.

#### Parameters
 property\_animation

The PropertyAnimation to be accessed

 value\_ptr

The value will be retrieved into this pointer

#### Returns

true on success, false on failure

#define property\_animation\_set\_to\_gpoint ( property\_animation, value\_ptr)

Convenience function to set the 'to' [GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) value of property animation handle.

#### Parameters
 property\_animation

The PropertyAnimation to be accessed

 value\_ptr

Pointer to the new value

#### Returns

true on success, false on failure

#define property\_animation\_get\_to\_int16 ( property\_animation, value\_ptr)

Convenience function to retrieve the 'to' int16\_t value from property animation handle.

#### Parameters
 property\_animation

The PropertyAnimation to be accessed

 value\_ptr

The value will be retrieved into this pointer

#### Returns

true on success, false on failure

#define property\_animation\_set\_to\_int16 ( property\_animation, value\_ptr)

Convenience function to set the 'to' int16\_t value of property animation handle.

#### Parameters
 property\_animation

The PropertyAnimation to be accessed

 value\_ptr

Pointer to the new value

#### Returns

true on success, false on failure

#define property\_animation\_get\_subject ( property\_animation, value\_ptr)

Retrieve the subject of a property animation.

#### Parameters
 property\_animation

The PropertyAnimation to be accessed

 value\_ptr

Pointer used to store the subject of this property animation

#### Returns

The subject of this PropertyAnimation

#define property\_animation\_set\_subject ( property\_animation, value\_ptr)

Set the subject of a property animation.

#### Parameters
 property\_animation

The PropertyAnimation to be accessed

 value\_ptr

Pointer to the new subject value


---


---

# RotBitmapLayer

Source: https://developer.repebble.com/docs/c/User_Interface/Layers/RotBitmapLayer/

Layer that displays a rotated bitmap image.

A RotBitmapLayer is like a [BitmapLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/BitmapLayer.md) but has the ability to be rotated (by default, around its center). The amount of rotation is specified using [rot\_bitmap\_layer\_set\_angle()](https://developer.repebble.com/docs/c/User_Interface/Layers/RotBitmapLayer.md#rot_bitmap_layer_set_angle) or [rot\_bitmap\_layer\_increment\_angle()](https://developer.repebble.com/docs/c/User_Interface/Layers/RotBitmapLayer.md#rot_bitmap_layer_increment_angle). The rotation argument to those functions is specified as an amount of clockwise rotation, where the value 0x10000 represents a full 360 degree rotation and 0 represent no rotation, and it scales linearly between those values, just like [sin\_lookup](https://developer.repebble.com/docs/c/Foundation/Math.md#sin_lookup).

The center of rotation in the source bitmap is always placed at the center of the RotBitmapLayer and the size of the RotBitmapLayer is automatically calculated so that the entire Bitmap can fit in at all rotation angles.

For example, if the image is 10px wide and high, the RotBitmapLayer will be 14px wide ( sqrt(10^2+10^2) ).

By default, the center of rotation in the source bitmap is the center of the bitmap but you can call [rot\_bitmap\_set\_src\_ic()](https://developer.repebble.com/docs/c/User_Interface/Layers/RotBitmapLayer.md#rot_bitmap_set_src_ic) to change the center of rotation.

## Function Documentation

RotBitmapLayer \* rot\_bitmap\_layer\_create(GBitmap \* bitmap)

Creates a new RotBitmapLayer on the heap and initializes it with the default values:

- Angle: 0

- Compositing mode: GCompOpAssign

- Corner clip color: GColorClear

#### Parameters
 bitmap

The bitmap to display in this RotBitmapLayer

#### Returns

A pointer to the RotBitmapLayer. `NULL` if the RotBitmapLayer could not be created

void rot\_bitmap\_layer\_destroy(RotBitmapLayer \* bitmap)

Destroys a RotBitmapLayer and frees all associated memory.

##### Note

It is the developer responsibility to free the GBitmap.

#### Parameters
 bitmap

The RotBitmapLayer to destroy.

void rot\_bitmap\_layer\_set\_corner\_clip\_color(RotBitmapLayer \* bitmap, GColor color)

Defines what color to use in areas that are not covered by the source bitmap. By default this is GColorClear.

#### Parameters
 bitmap

The RotBitmapLayer on which to change the corner clip color

 color

The corner clip color

void rot\_bitmap\_layer\_set\_angle(RotBitmapLayer \* bitmap, int32\_t angle)

Sets the rotation angle of this RotBitmapLayer.

#### Parameters
 bitmap

The RotBitmapLayer on which to change the rotation

 angle

Rotation is an integer between 0 (no rotation) and 0x10000 (360 degree rotation).

#### See Also
[sin\_lookup()](https://developer.repebble.com/docs/c/Foundation/Math.md#sin_lookup)

void rot\_bitmap\_layer\_increment\_angle(RotBitmapLayer \* bitmap, int32\_t angle\_change)

Change the rotation angle of this RotBitmapLayer.

#### Parameters
 bitmap

The RotBitmapLayer on which to change the rotation

 angle\_change

The rotation angle change

void rot\_bitmap\_set\_src\_ic(RotBitmapLayer \* bitmap, [GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) ic)

Defines the only point that will not be affected by the rotation in the source bitmap.

For example, if you pass [GPoint(0, 0)](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint), the image will rotate around the top-left corner.

This point is always projected at the center of the RotBitmapLayer. Calling this function automatically adjusts the width and height of the RotBitmapLayer so that the entire bitmap can fit inside the layer at all rotation angles.

#### Parameters
 bitmap

The RotBitmapLayer on which to change the rotation

 ic

The only point in the original image that will not be affected by the rotation.

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

void rot\_bitmap\_set\_compositing\_mode(RotBitmapLayer \* bitmap, [GCompOp](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GCompOp) mode)

Sets the compositing mode of how the bitmap image is composited onto what has been drawn beneath the RotBitmapLayer. By default this is GCompOpAssign. The RotBitmapLayer is automatically marked dirty after this operation.

#### Parameters
 bitmap

The RotBitmapLayer on which to change the rotation

 mode

The compositing mode to set

#### See Also
[GCompOp](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GCompOp)

void rot\_bitmap\_set\_compositing\_mode(RotBitmapLayer \* bitmap, [GCompOp](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GCompOp) mode)

Sets the compositing mode of how the bitmap image is composited onto what has been drawn beneath the RotBitmapLayer. By default this is GCompOpAssign. The RotBitmapLayer is automatically marked dirty after this operation.

#### Parameters
 bitmap

The RotBitmapLayer on which to change the rotation

 mode

The compositing mode to set

#### See Also
[GCompOp](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GCompOp)

void rot\_bitmap\_set\_compositing\_mode(RotBitmapLayer \* bitmap, [GCompOp](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GCompOp) mode)

Sets the compositing mode of how the bitmap image is composited onto what has been drawn beneath the RotBitmapLayer. By default this is GCompOpAssign, i.e. transparency disabled. The RotBitmapLayer is automatically marked dirty after this operation.

#### Parameters
 bitmap

The RotBitmapLayer on which to change the rotation

 mode

The compositing mode to set

#### See Also
[GCompOp](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GCompOp)

Layer \* rot\_bitmap\_layer\_get\_layer(const RotBitmapLayer \* rot\_bitmap\_layer)

Gets the "root" Layer of the RotBitmapLayer, which is the parent for the sub- layers used for its implementation.

#### Parameters
 rot\_bitmap\_layer

Pointer to the RotBitmapLayer for which to get the "root" Layer

#### Returns

The "root" Layer of the RotBitmapLayer.

## Typedef Documentation

 typedef struct RotBitmapLayer RotBitmapLayer


---


---

# ScrollLayer

Source: https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer/

Layer that scrolls its contents, animated.

![](https://developer.repebble.com/assets/images/docs/c/aplite/scroll_layer.png) ![](https://developer.repebble.com/assets/images/docs/c/aplite/scroll_layer.png) ![](https://developer.repebble.com/assets/images/docs/c/aplite/scroll_layer.png) ![](https://developer.repebble.com/assets/images/docs/c/aplite/scroll_layer.png) ![](https://developer.repebble.com/assets/images/docs/c/aplite/scroll_layer.png)

### Key Points

- Facilitates vertical scrolling of a layer sub-hierarchy zero or more arbitrary layers. The example image shows a scroll layer containing one large TextLayer.

- Shadows to indicate that there is more content are automatically drawn on top of the content. When the end of the scroll layer is reached, the shadow will automatically be retracted.

- Scrolling from one offset to another is animated implicitly by default.

- The scroll layer contains a "content" sub-layer, which is the layer that is actually moved up an down. Any layer that is a child of this "content" sub-layer, will be moved as well. Effectively, an entire layout of layers can be scrolled this way. Use the convenience function [scroll\_layer\_add\_child()](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md#scroll_layer_add_child) to add child layers to the "content" sub-layer.

- The scroll layer needs to be informed of the total size of the contents, in order to calculate from and to what point it should be able to scroll. Use [scroll\_layer\_set\_content\_size()](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md#scroll_layer_set_content_size) to set the size of the contents.

- The button behavior is set up, using the convenience function [scroll\_layer\_set\_click\_config\_onto\_window()](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md#scroll_layer_set_click_config_onto_window). This will associate the UP and DOWN buttons with scrolling up and down.

- The SELECT button can be configured by installing a click configuration provider using [scroll\_layer\_set\_callbacks()](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md#scroll_layer_set_callbacks).

- To scroll programmatically to a certain offset, use [scroll\_layer\_set\_content\_offset()](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md#scroll_layer_set_content_offset).

- It is possible to get called back for each scrolling increment, by installing the `.content_offset_changed_handler` callback using [scroll\_layer\_set\_callbacks()](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md#scroll_layer_set_callbacks).

- Only vertical scrolling is supported at the moment. 

## Function Documentation

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

ScrollLayer \* scroll\_layer\_create([GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) frame)

Creates a new ScrollLayer on the heap and initalizes it with the default values:

- Clips: `true`

- Hidden: `false`

- Content size: `frame.size`

- Content offset: [GPointZero](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPointZero)

- Callbacks: None (`NULL` for each one)

- Callback context: `NULL`

#### Returns

A pointer to the ScrollLayer. `NULL` if the ScrollLayer could not be created

ScrollLayer \* scroll\_layer\_create([GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) frame)

Creates a new ScrollLayer on the heap and initalizes it with the default values:

- Clips: `true`

- Hidden: `false`

- Content size: `frame.size`

- Content offset: [GPointZero](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPointZero)

- Callbacks: None (`NULL` for each one)

- Callback context: `NULL`

#### Returns

A pointer to the ScrollLayer. `NULL` if the ScrollLayer could not be created

ScrollLayer \* scroll\_layer\_create([GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) frame)

Creates a new ScrollLayer on the heap and initializes it with the default values:

- Clips: `true`

- Hidden: `false`

- Content size: `frame.size`

- Content offset: [GPointZero](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPointZero)

- Callbacks: None (`NULL` for each one)

- Callback context: `NULL`

#### Returns

A pointer to the ScrollLayer. `NULL` if the ScrollLayer could not be created

void scroll\_layer\_destroy(ScrollLayer \* scroll\_layer)

Destroys a ScrollLayer previously created by scroll\_layer\_create.

Layer \* scroll\_layer\_get\_layer(const ScrollLayer \* scroll\_layer)

Gets the "root" Layer of the scroll layer, which is the parent for the sub- layers used for its implementation.

#### Parameters
 scroll\_layer

Pointer to the ScrollLayer for which to get the "root" Layer

#### Returns

The "root" Layer of the scroll layer.

void scroll\_layer\_add\_child(ScrollLayer \* scroll\_layer, Layer \* child)

Adds the child layer to the content sub-layer of the ScrollLayer. This will make the child layer part of the scrollable contents. The content sub-layer of the ScrollLayer will become the parent of the child layer.

##### Note

You may need to update the size of the scrollable contents using [scroll\_layer\_set\_content\_size()](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md#scroll_layer_set_content_size).

#### Parameters
 scroll\_layer

The ScrollLayer to which to add the child layer.

 child

The Layer to add to the content sub-layer of the ScrollLayer.

void scroll\_layer\_set\_click\_config\_onto\_window(ScrollLayer \* scroll\_layer, struct Window \* window)

Convenience function to set the [ClickConfigProvider](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ClickConfigProvider) callback on the given window to scroll layer's internal click config provider. This internal click configuration provider, will set up the default UP & DOWN scrolling behavior. This function calls [window\_set\_click\_config\_provider\_with\_context](https://developer.repebble.com/docs/c/User_Interface/Window.md#window_set_click_config_provider_with_context) to accomplish this.

If you application has set a `.click_config_provider` callback using [scroll\_layer\_set\_callbacks()](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md#scroll_layer_set_callbacks), this will be called by the internal click config provider, after configuring the UP & DOWN buttons. This allows your application to configure the SELECT button behavior and optionally override the UP & DOWN button behavior. The callback context for the SELECT click recognizer is automatically set to the scroll layer's context (see [scroll\_layer\_set\_context()](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md#scroll_layer_set_context) ). This context is passed into [ClickHandler](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ClickHandler) callbacks. For the UP and DOWN buttons, the scroll layer itself is passed in by default as the callback context in order to deal with those buttons presses to scroll up and down automatically.

#### Parameters
 scroll\_layer

The ScrollLayer that needs to receive click events.

 window

The window for which to set the click configuration.

#### See Also
[Clicks](https://developer.repebble.com/docs/c/User_Interface/Clicks.md)  
[window\_set\_click\_config\_provider\_with\_context](https://developer.repebble.com/docs/c/User_Interface/Window.md#window_set_click_config_provider_with_context)

void scroll\_layer\_set\_callbacks(ScrollLayer \* scroll\_layer, [ScrollLayerCallbacks](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md#ScrollLayerCallbacks) callbacks)

Sets the callbacks that the scroll layer exposes. The `context` as set by [scroll\_layer\_set\_context()](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md#scroll_layer_set_context) is passed into each of the callbacks. See [ScrollLayerCallbacks](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md#ScrollLayerCallbacks) for the different callbacks.

##### Note

If the `context` is NULL, a pointer to scroll\_layer is used as context parameter instead when calling callbacks.

#### Parameters
 scroll\_layer

The ScrollLayer for which to assign new callbacks.

 callbacks

The new callbacks.

void scroll\_layer\_set\_context(ScrollLayer \* scroll\_layer, void \* context)

Sets a new callback context. This context is passed into the scroll layer's callbacks and also the [ClickHandler](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ClickHandler) for the SELECT button. If `NULL` or not set, the context defaults to a pointer to the ScrollLayer itself.

#### Parameters
 scroll\_layer

The ScrollLayer for which to assign the new callback context.

 context

The new callback context.

#### See Also
[scroll\_layer\_set\_click\_config\_onto\_window](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md#scroll_layer_set_click_config_onto_window)  
[scroll\_layer\_set\_callbacks](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md#scroll_layer_set_callbacks)

void scroll\_layer\_set\_content\_offset(ScrollLayer \* scroll\_layer, [GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) offset, bool animated)

Scrolls to the given offset, optionally animated.

##### Notes

When scrolling down, the offset's `.y` decrements. When scrolling up, the offset's `.y` increments. If scrolled completely to the top, the offset is [GPointZero](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPointZero).

The `.x` field must be `0`. Horizontal scrolling is not supported.

#### Parameters
 scroll\_layer

The ScrollLayer for which to set the content offset

 offset

The final content offset

 animated

Pass in `true` to animate to the new content offset, or `false` to set the new content offset without animating.

#### See Also
[scroll\_layer\_get\_content\_offset](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md#scroll_layer_get_content_offset)

[GPoint](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GPoint) scroll\_layer\_get\_content\_offset(ScrollLayer \* scroll\_layer)

Gets the point by which the contents are offset.

#### Parameters
 scroll\_layer

The ScrollLayer for which to get the content offset

#### See Also
[scroll\_layer\_set\_content\_offset](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md#scroll_layer_set_content_offset)

void scroll\_layer\_set\_content\_size(ScrollLayer \* scroll\_layer, [GSize](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GSize) size)

Sets the size of the contents layer. This determines the area that is scrollable. At the moment, this needs to be set "manually" and is not derived from the geometry of the contents layers.

#### Parameters
 scroll\_layer

The ScrollLayer for which to set the content size.

 size

The new content size.

#### See Also
[scroll\_layer\_get\_content\_size](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md#scroll_layer_get_content_size)

[GSize](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GSize) scroll\_layer\_get\_content\_size(const ScrollLayer \* scroll\_layer)

Gets the size of the contents layer.

#### Parameters
 scroll\_layer

The ScrollLayer for which to get the content size

#### See Also
[scroll\_layer\_set\_content\_size](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md#scroll_layer_set_content_size)

void scroll\_layer\_set\_frame(ScrollLayer \* scroll\_layer, [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) frame)

Set the frame of the scroll layer and adjusts the internal layers' geometry accordingly. The scroll layer is marked dirty automatically.

#### Parameters
 scroll\_layer

The ScrollLayer for which to set the frame

 frame

The new frame

void scroll\_layer\_scroll\_up\_click\_handler([ClickRecognizerRef](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ClickRecognizerRef) recognizer, void \* context)

The click handlers for the UP button that the scroll layer will install as part of [scroll\_layer\_set\_click\_config\_onto\_window()](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md#scroll_layer_set_click_config_onto_window).

##### Note

This handler is exposed, in case one wants to implement an alternative handler for the UP button, as a way to invoke the default behavior.

#### Parameters
 recognizer

The click recognizer for which the handler is called

 context

A void pointer to the ScrollLayer that is the context of the click event

void scroll\_layer\_scroll\_down\_click\_handler([ClickRecognizerRef](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ClickRecognizerRef) recognizer, void \* context)

The click handlers for the DOWN button that the scroll layer will install as part of [scroll\_layer\_set\_click\_config\_onto\_window()](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md#scroll_layer_set_click_config_onto_window).

##### Note

This handler is exposed, in case one wants to implement an alternative handler for the DOWN button, as a way to invoke the default behavior.

#### Parameters
 recognizer

The click recognizer for which the handler is called

 context

A void pointer to the ScrollLayer that is the context of the click event

void scroll\_layer\_set\_shadow\_hidden(ScrollLayer \* scroll\_layer, bool hidden)

Sets the visibility of the scroll layer shadow. If the visibility has changed, [layer\_mark\_dirty()](https://developer.repebble.com/docs/c/User_Interface/Layers.md#layer_mark_dirty) will be called automatically on the scroll layer.

#### Parameters
 scroll\_layer

The scroll layer for which to set the shadow visibility

 hidden

Supply `true` to make the shadow hidden, or `false` to make it non-hidden.

bool scroll\_layer\_get\_shadow\_hidden(const ScrollLayer \* scroll\_layer)

Gets the visibility of the scroll layer shadow.

#### Parameters
 scroll\_layer

The scroll layer for which to get the visibility

#### Returns

True if the shadow is hidden, false if it is not hidden.

void scroll\_layer\_set\_paging(ScrollLayer \* scroll\_layer, bool paging\_enabled)

Enables or disables paging of the ScrollLayer (default: disabled). When enabled, every button press will change the scroll offset by the frame's height.

#### Parameters
 scroll\_layer

The scroll layer for which to enable or disable paging

 paging\_enabled

True, if paging should be enabled. False to enable.

bool scroll\_layer\_get\_paging(ScrollLayer \* scroll\_layer)

Check whether or not the ScrollLayer uses paging when pressing buttons.

#### Parameters
 scroll\_layer

The scroll layer for which to get the paging behavior.

#### Returns

True, if paging is enabled; false otherwise.

ContentIndicator \* scroll\_layer\_get\_content\_indicator(ScrollLayer \* scroll\_layer)

Gets the ContentIndicator for a ScrollLayer.

#### Parameters
 scroll\_layer

The ScrollLayer for which to get the ContentIndicator

#### Returns

A pointer to the ContentIndicator, or `NULL` upon failure.

ContentIndicator \* content\_indicator\_create(void)

Creates a ContentIndicator on the heap.

#### Returns

A pointer to the ContentIndicator. `NULL` if the ContentIndicator could not be created.

void content\_indicator\_destroy(ContentIndicator \* content\_indicator)

Destroys a ContentIndicator previously created using [content\_indicator\_create()](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md#content_indicator_create).

#### Parameters
 content\_indicator

The ContentIndicator to destroy.

bool content\_indicator\_configure\_direction(ContentIndicator \* content\_indicator, [ContentIndicatorDirection](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md#ContentIndicatorDirection) direction, const [ContentIndicatorConfig](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md#ContentIndicatorConfig) \* config)

Configures a ContentIndicator for the given direction.

#### Parameters
 content\_indicator

The ContentIndicator to configure.

 direction

The direction for which to configure the ContentIndicator.

 config

The configuration to use to configure the ContentIndicator. If NULL, the data for the specified direction will be reset.

#### Returns

True if the ContentIndicator was successfully configured for the given direction, false otherwise.

bool content\_indicator\_get\_content\_available(ContentIndicator \* content\_indicator, [ContentIndicatorDirection](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md#ContentIndicatorDirection) direction)

Retrieves the availability status of content in the given direction.

#### Parameters
 content\_indicator

The ContentIndicator for which to get the content availability.

 direction

The direction for which to get the content availability.

#### Returns

True if content is available in the given direction, false otherwise.

void content\_indicator\_set\_content\_available(ContentIndicator \* content\_indicator, [ContentIndicatorDirection](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md#ContentIndicatorDirection) direction, bool available)

Sets the availability status of content in the given direction.

##### Note

If times\_out is enabled, calling this function resets any previously scheduled timeout timer for the ContentIndicator.

#### Parameters
 content\_indicator

The ContentIndicator for which to set the content availability.

 direction

The direction for which to set the content availability.

 available

Whether or not content is available.

## Data Structure Documentation

struct ContentIndicatorConfig

Struct used to configure directions for ContentIndicator.

#### Data Fields
Layer \* layer

The layer where the arrow indicator will be rendered when content is available.

bool times\_out

Whether the display of the arrow indicator should timeout.

[GAlign](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GAlign) alignment

The alignment of the arrow within the provided layer.

struct [ContentIndicatorConfig](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md#ContentIndicatorConfig) colors
#### See Also
[content\_indicator\_configure\_direction](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md#content_indicator_configure_direction)

struct ScrollLayerCallbacks

All the callbacks that the ScrollLayer exposes for use by applications.

##### Note

The context parameter can be set using [scroll\_layer\_set\_context()](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md#scroll_layer_set_context) and gets passed in as context with all of these callbacks.

#### Data Fields
[ClickConfigProvider](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ClickConfigProvider) click\_config\_provider

Provider function to set up the SELECT button handlers. This will be called after the scroll layer has configured the click configurations for the up/down buttons, so it can also be used to modify the default up/down scrolling behavior.

[ScrollLayerCallback](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md#ScrollLayerCallback) content\_offset\_changed\_handler

Called every time the the content offset changes. During a scrolling animation, it will be called for each intermediary offset as well.

## Enum Documentation

enum ContentIndicatorDirection

Value to describe directions for ContentIndicator.

content\_indicator\_configure\_direction content\_indicator\_set\_content\_available

#### Enumerators
ContentIndicatorDirectionUp

The up direction.

ContentIndicatorDirectionDown

The down direction.

NumContentIndicatorDirections

The number of supported directions.

## Typedef Documentation

 typedef struct ScrollLayer ScrollLayer

 typedef void(\* ScrollLayerCallback)(struct ScrollLayer \*scroll\_layer, void \*context) 

Function signature for the `.content_offset_changed_handler` callback.

 typedef struct ContentIndicator ContentIndicator


---


---

# SimpleMenuLayer

Source: https://developer.repebble.com/docs/c/User_Interface/Layers/SimpleMenuLayer/

Wrapper around [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md), that uses static data to display a list menu.

![](https://developer.repebble.com/assets/images/docs/c/aplite/simple_menu_layer.png) ![](https://developer.repebble.com/assets/images/docs/c/aplite/simple_menu_layer.png) ![](https://developer.repebble.com/assets/images/docs/c/aplite/simple_menu_layer.png) ![](https://developer.repebble.com/assets/images/docs/c/aplite/simple_menu_layer.png) ![](https://developer.repebble.com/assets/images/docs/c/aplite/simple_menu_layer.png)

## Function Documentation

SimpleMenuLayer \* simple\_menu\_layer\_create([GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) frame, Window \* window, const [SimpleMenuSection](https://developer.repebble.com/docs/c/User_Interface/Layers/SimpleMenuLayer.md#SimpleMenuSection) \* sections, int32\_t num\_sections, void \* callback\_context)

Creates a new SimpleMenuLayer on the heap and initializes it. It also sets the internal click configuration provider onto given window.

##### Notes

The `sections` array is not deep-copied and can therefore not be stack allocated, but needs to be backed by long-lived storage.

This function does not add the menu's layer to the window.

#### Parameters
 frame

The frame at which to initialize the menu

 window

The window onto which to set the click configuration provider

 sections

Array with sections that need to be displayed in the menu

 num\_sections

The number of sections in the `sections` array.

 callback\_context

Pointer to application specific data, that is passed into the callbacks.

#### Returns

A pointer to the SimpleMenuLayer. `NULL` if the SimpleMenuLayer could not be created

void simple\_menu\_layer\_destroy(SimpleMenuLayer \* menu\_layer)

Destroys a SimpleMenuLayer previously created by simple\_menu\_layer\_create.

Layer \* simple\_menu\_layer\_get\_layer(const SimpleMenuLayer \* simple\_menu)

Gets the "root" Layer of the simple menu layer, which is the parent for the sub-layers used for its implementation.

#### Parameters
 simple\_menu

Pointer to the SimpleMenuLayer for which to get the "root" Layer

#### Returns

The "root" Layer of the menu layer.

int simple\_menu\_layer\_get\_selected\_index(const SimpleMenuLayer \* simple\_menu)

Gets the row index of the currently selection menu item.

#### Parameters
 simple\_menu

The SimpleMenuLayer for which to get the current selected row index.

void simple\_menu\_layer\_set\_selected\_index(SimpleMenuLayer \* simple\_menu, int32\_t index, bool animated)

Selects the item in the first section at given row index.

#### Parameters
 simple\_menu

The SimpleMenuLayer for which to change the selection

 index

The row index of the item to select

 animated

Supply `true` to animate changing the selection, or `false` to change the selection instantly.

MenuLayer \* simple\_menu\_layer\_get\_menu\_layer(SimpleMenuLayer \* simple\_menu)

#### Parameters
 simple\_menu

The [SimpleMenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/SimpleMenuLayer.md) to get the [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md) from.

#### Returns

The [MenuLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md).

## Data Structure Documentation

struct SimpleMenuItem

Data structure containing the information of a menu item.

#### Data Fields
const char \* title

The title of the menu item. Required.

const char \* subtitle

The subtitle of the menu item. Optional, leave `NULL` if unused.

GBitmap \* icon

The icon of the menu item. Optional, leave `NULL` if unused.

[SimpleMenuLayerSelectCallback](https://developer.repebble.com/docs/c/User_Interface/Layers/SimpleMenuLayer.md#SimpleMenuLayerSelectCallback) callback

The callback that needs to be called upon a click on the SELECT button. Optional, leave `NULL` if unused.

struct SimpleMenuSection

Data structure containing the information of a menu section.

#### Data Fields
const char \* title

Title of the section. Optional, leave `NULL` if unused.

const [SimpleMenuItem](https://developer.repebble.com/docs/c/User_Interface/Layers/SimpleMenuLayer.md#SimpleMenuItem) \* items

Array of items in the section.

[uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) num\_items

Number of items in the `.items` array.

## Typedef Documentation

 typedef struct SimpleMenuLayer SimpleMenuLayer

 typedef void(\* SimpleMenuLayerSelectCallback)(int index, void \*context) 

Function signature for the callback to handle the event that a user hits the SELECT button.

#### Parameters
 index

The row index of the item

 context

The callback context


---


---

# StatusBarLayer

Source: https://developer.repebble.com/docs/c/User_Interface/Layers/StatusBarLayer/

Layer that serves as a configurable status bar.

## Function Documentation

StatusBarLayer \* status\_bar\_layer\_create(void)

Creates a new StatusBarLayer on the heap and initializes it with the default values.

- Text color: [GColorBlack](https://developer.repebble.com/docs/c/Graphics/Graphics_Types/Color_Definitions.md#GColorBlack)

- Background color: [GColorWhite](https://developer.repebble.com/docs/c/Graphics/Graphics_Types/Color_Definitions.md#GColorWhite)

- Frame: `GRect(0, 0, screen_width, STATUS_BAR_LAYER_HEIGHT)` The status bar is automatically marked dirty after this operation. You can call [layer\_set\_frame()](https://developer.repebble.com/docs/c/User_Interface/Layers.md#layer_set_frame) to create a StatusBarLayer of a different width.

```
// Change the status bar width to make space for the action barint16\_t width = layer\_get\_bounds(root\_layer).size.w - ACTION\_BAR\_WIDTH;GRect frame = GRect(0, 0, width, STATUS\_BAR\_LAYER\_HEIGHT);layer\_set\_frame(status\_bar\_layer\_get\_layer(status\_bar), frame);layer\_add\_child(root\_layer, status\_bar\_layer\_get\_layer(status\_bar));
```

#### Returns

A pointer to the StatusBarLayer, which will be allocated to the heap, `NULL` if the StatusBarLayer could not be created

void status\_bar\_layer\_destroy(StatusBarLayer \* status\_bar\_layer)

Destroys a StatusBarLayer previously created by status\_bar\_layer\_create.

#### Parameters
 status\_bar\_layer

The StatusBarLayer to destroy

Layer \* status\_bar\_layer\_get\_layer(StatusBarLayer \* status\_bar\_layer)

Gets the "root" Layer of the status bar, which is the parent for the sub- layers used for its implementation.

##### Note

The result is always equal to `(Layer *) status_bar_layer`.

#### Parameters
 status\_bar\_layer

Pointer to the StatusBarLayer for which to get the "root" Layer

#### Returns

The "root" Layer of the status bar.

GColor status\_bar\_layer\_get\_background\_color(const StatusBarLayer \* status\_bar\_layer)

Gets background color of StatusBarLayer.

#### Parameters
 status\_bar\_layer

The StatusBarLayer of which to get the color

#### Returns

GColor of background color property

GColor status\_bar\_layer\_get\_foreground\_color(const StatusBarLayer \* status\_bar\_layer)

Gets foreground color of StatusBarLayer.

#### Parameters
 status\_bar\_layer

The StatusBarLayer of which to get the color

#### Returns

GColor of foreground color property

void status\_bar\_layer\_set\_colors(StatusBarLayer \* status\_bar\_layer, GColor background, GColor foreground)

Sets the background and foreground colors of StatusBarLayer.

#### Parameters
 status\_bar\_layer

The StatusBarLayer of which to set the colors

 background

The new GColor to set for background

 foreground

The new GColor to set for text and other foreground elements

void status\_bar\_layer\_set\_separator\_mode(StatusBarLayer \* status\_bar\_layer, [StatusBarLayerSeparatorMode](https://developer.repebble.com/docs/c/User_Interface/Layers/StatusBarLayer.md#StatusBarLayerSeparatorMode) mode)

Sets the mode of the StatusBarLayer separator, to help divide it from content.

#### Parameters
 status\_bar\_layer

The StatusBarLayer of which to set the separator mode

 mode

Determines the separator mode

## Enum Documentation

enum StatusBarLayerSeparatorMode

Values that are used to indicate the different status bar separator modes.

#### Enumerators
StatusBarLayerSeparatorModeNone

The default mode. No separator will be shown.

StatusBarLayerSeparatorModeDotted

A dotted separator at the bottom of the status bar.

## Typedef Documentation

 typedef struct StatusBarLayer StatusBarLayer

## Macro Definition Documentation

#define STATUS\_BAR\_LAYER\_HEIGHT [\_STATUS\_BAR\_LAYER\_HEIGHT](https://developer.repebble.com/docs/c/User_Interface/Layers/StatusBarLayer.md#_STATUS_BAR_LAYER_HEIGHT)(PBL\_PLATFORM\_TYPE\_CURRENT)

The fixed height of the status bar, including separator height.

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define \_STATUS\_BAR\_LAYER\_HEIGHT ( plat)

The fixed height of the status bar, including separator height, for all platforms.

#define \_STATUS\_BAR\_LAYER\_HEIGHT ( plat)

The fixed height of the status bar, including separator height, for all platforms.

#define \_STATUS\_BAR\_LAYER\_HEIGHT ( plat)

The fixed height of the status bar, including separator height, for all platforms.


---


---

# TextLayer

Source: https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer/

Layer that displays and formats a text string.

![](https://developer.repebble.com/assets/images/docs/c/aplite/text_layer.png) ![](https://developer.repebble.com/assets/images/docs/c/aplite/text_layer.png) ![](https://developer.repebble.com/assets/images/docs/c/aplite/text_layer.png) ![](https://developer.repebble.com/assets/images/docs/c/aplite/text_layer.png) ![](https://developer.repebble.com/assets/images/docs/c/aplite/text_layer.png)

The geometric information (bounds, frame) of the Layer is used as the "box" in which the text is drawn. The [TextLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md) also has a number of other properties that influence how the text is drawn. Most important of these properties are: a pointer to the string to draw itself, the font, the text color, the background color of the layer, the overflow mode and alignment of the text inside the layer.

## Function Documentation

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

TextLayer \* text\_layer\_create([GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) frame)

Creates a new TextLayer on the heap and initializes it with the default values.

- Font: Raster Gothic 14-point Boldface (system font)

- Text Alignment: GTextAlignmentLeft

- Text color: [GColorBlack](https://developer.repebble.com/docs/c/Graphics/Graphics_Types/Color_Definitions.md#GColorBlack)

- Background color: [GColorWhite](https://developer.repebble.com/docs/c/Graphics/Graphics_Types/Color_Definitions.md#GColorWhite)

- Clips: `true`

- Hidden: `false`

- Caching: `false`

The text layer is automatically marked dirty after this operation.

#### Parameters
 frame

The frame with which to initialze the TextLayer

#### Returns

A pointer to the TextLayer. `NULL` if the TextLayer could not be created

TextLayer \* text\_layer\_create([GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) frame)

Creates a new TextLayer on the heap and initializes it with the default values.

- Font: Raster Gothic 14-point Boldface (system font)

- Text Alignment: GTextAlignmentLeft

- Text color: [GColorBlack](https://developer.repebble.com/docs/c/Graphics/Graphics_Types/Color_Definitions.md#GColorBlack)

- Background color: [GColorWhite](https://developer.repebble.com/docs/c/Graphics/Graphics_Types/Color_Definitions.md#GColorWhite)

- Clips: `true`

- Hidden: `false`

- Caching: `false`

The text layer is automatically marked dirty after this operation.

#### Parameters
 frame

The frame with which to initialze the TextLayer

#### Returns

A pointer to the TextLayer. `NULL` if the TextLayer could not be created

TextLayer \* text\_layer\_create([GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) frame)

Creates a new TextLayer on the heap and initializes it with the default values.

- Font: Raster Gothic 14-point Boldface (system font)

- Text Alignment: GTextAlignmentLeft

- Text color: [GColorBlack](https://developer.repebble.com/docs/c/Graphics/Graphics_Types/Color_Definitions.md#GColorBlack)

- Background color: [GColorWhite](https://developer.repebble.com/docs/c/Graphics/Graphics_Types/Color_Definitions.md#GColorWhite)

- Clips: `true`

- Hidden: `false`

- Caching: `false`

The text layer is automatically marked dirty after this operation.

#### Parameters
 frame

The frame with which to initialize the TextLayer

#### Returns

A pointer to the TextLayer. `NULL` if the TextLayer could not be created

void text\_layer\_destroy(TextLayer \* text\_layer)

Destroys a TextLayer previously created by text\_layer\_create.

Layer \* text\_layer\_get\_layer(TextLayer \* text\_layer)

Gets the "root" Layer of the text layer, which is the parent for the sub- layers used for its implementation.

#### Parameters
 text\_layer

Pointer to the TextLayer for which to get the "root" Layer

#### Returns

The "root" Layer of the text layer.

void text\_layer\_set\_text(TextLayer \* text\_layer, const char \* text)

Sets the pointer to the string where the TextLayer is supposed to find the text at a later point in time, when it needs to draw itself.

##### Note

The string is not copied, so its buffer most likely cannot be stack allocated, but is recommended to be a buffer that is long-lived, at least as long as the TextLayer is part of a visible Layer hierarchy.

#### Parameters
 text\_layer

The TextLayer of which to set the text

 text

The new text to set onto the TextLayer. This must be a null-terminated and valid UTF-8 string!

#### See Also
[text\_layer\_get\_text](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md#text_layer_get_text)

const char \* text\_layer\_get\_text(TextLayer \* text\_layer)

Gets the pointer to the string that the TextLayer is using.

#### Parameters
 text\_layer

The TextLayer for which to get the text

#### See Also
[text\_layer\_set\_text](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md#text_layer_set_text)

void text\_layer\_set\_background\_color(TextLayer \* text\_layer, GColor color)

Sets the background color of the bounding box that will be drawn behind the text.

#### Parameters
 text\_layer

The TextLayer of which to set the background color

 color

The new GColor to set the background to

#### See Also
[text\_layer\_set\_text\_color](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md#text_layer_set_text_color)

void text\_layer\_set\_text\_color(TextLayer \* text\_layer, GColor color)

Sets the color of text that will be drawn.

#### Parameters
 text\_layer

The TextLayer of which to set the text color

 color

The new GColor to set the text color to

#### See Also
[text\_layer\_set\_background\_color](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md#text_layer_set_background_color)

void text\_layer\_set\_overflow\_mode(TextLayer \* text\_layer, [GTextOverflowMode](https://developer.repebble.com/docs/c/Graphics/Drawing_Text.md#GTextOverflowMode) line\_mode)

Sets the line break mode of the TextLayer.

#### Parameters
 text\_layer

The TextLayer of which to set the overflow mode

 line\_mode

The new [GTextOverflowMode](https://developer.repebble.com/docs/c/Graphics/Drawing_Text.md#GTextOverflowMode) to set

void text\_layer\_set\_font(TextLayer \* text\_layer, [GFont](https://developer.repebble.com/docs/c/Graphics/Fonts.md#GFont) font)

Sets the font of the TextLayer.

#### Parameters
 text\_layer

The TextLayer of which to set the font

 font

The new [GFont](https://developer.repebble.com/docs/c/Graphics/Fonts.md#GFont) for the TextLayer

#### See Also
[fonts\_get\_system\_font](https://developer.repebble.com/docs/c/Graphics/Fonts.md#fonts_get_system_font)  
[fonts\_load\_custom\_font](https://developer.repebble.com/docs/c/Graphics/Fonts.md#fonts_load_custom_font)

void text\_layer\_set\_text\_alignment(TextLayer \* text\_layer, [GTextAlignment](https://developer.repebble.com/docs/c/Graphics/Drawing_Text.md#GTextAlignment) text\_alignment)

Sets the alignment of the TextLayer.

#### Parameters
 text\_layer

The TextLayer of which to set the alignment

 text\_alignment

The new text alignment for the TextLayer

#### See Also
[GTextAlignment](https://developer.repebble.com/docs/c/Graphics/Drawing_Text.md#GTextAlignment)

void text\_layer\_enable\_screen\_text\_flow\_and\_paging(TextLayer \* text\_layer, uint8\_t inset)

Enables text flow following the boundaries of the screen and pagination that introduces extra line spacing at page breaks to avoid partially clipped lines for the TextLayer. If the TextLayer is part of a [ScrollLayer](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md) the ScrollLayer's frame will be used to configure paging.

##### Note

Make sure the TextLayer is part of the view hierarchy before calling this function. Otherwise it has no effect.

#### Parameters
 text\_layer

The TextLayer for which to enable text flow and paging

 inset

Additional amount of pixels to inset to the inside of the screen for text flow

#### See Also
[text\_layer\_restore\_default\_text\_flow\_and\_paging](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md#text_layer_restore_default_text_flow_and_paging)  
[graphics\_text\_attributes\_enable\_screen\_text\_flow](https://developer.repebble.com/docs/c/Graphics/Drawing_Text.md#graphics_text_attributes_enable_screen_text_flow)  
[graphics\_text\_attributes\_enable\_paging](https://developer.repebble.com/docs/c/Graphics/Drawing_Text.md#graphics_text_attributes_enable_paging)

void text\_layer\_restore\_default\_text\_flow\_and\_paging(TextLayer \* text\_layer)

Restores text flow and paging for the TextLayer to the rectangular defaults.

#### Parameters
 text\_layer

The TextLayer for which to restore text flow and paging

#### See Also
[text\_layer\_enable\_screen\_text\_flow\_and\_paging](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md#text_layer_enable_screen_text_flow_and_paging)  
[graphics\_text\_attributes\_restore\_default\_text\_flow](https://developer.repebble.com/docs/c/Graphics/Drawing_Text.md#graphics_text_attributes_restore_default_text_flow)  
[graphics\_text\_attributes\_restore\_default\_paging](https://developer.repebble.com/docs/c/Graphics/Drawing_Text.md#graphics_text_attributes_restore_default_paging)

[GSize](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GSize) text\_layer\_get\_content\_size(TextLayer \* text\_layer)

Calculates the size occupied by the current text of the TextLayer.

#### Parameters
 text\_layer

the TextLayer for which to calculate the text's size

#### Returns

The size occupied by the current text of the TextLayer

void text\_layer\_set\_size(TextLayer \* text\_layer, const [GSize](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GSize) max\_size)

Update the size of the text layer This is a convenience function to update the frame of the TextLayer.

#### Parameters
 text\_layer

The TextLayer of which to set the size

 max\_size

The new size for the TextLayer

## Typedef Documentation

 typedef struct TextLayer TextLayer


---


---

# Window

Source: https://developer.repebble.com/docs/c/User_Interface/Window/

The basic building block of the user interface

Windows are the top-level elements in the UI hierarchy and the basic building blocks for a Pebble UI. A single window is always displayed at a time on Pebble, with the exception of when animating from one window to the other, which, in that case, is managed by the window stack. You can stack windows on top of each other, but only the topmost window will be visible.

Users wearing a Pebble typically interact with the content and media displayed in a window, clicking and pressing buttons on the watch, depending on what they see and wish to respond to in a window.

Windows serve to display a hierarchy of layers on the screen and handle user input. When a window is visible, its root Layer (and all its child layers) are drawn onto the screen automatically.

You need a window, which always fills the entire screen, to display images, text, and graphics in your Pebble app. A layer by itself doesn’t display on Pebble; it must be in the current window’s layer hierarchy to be visible.

The Window Stack serves as the global manager of what window is presented and makes sure that input events are forwarded to the topmost window.

Refer to the

[User Interface Layers chapter in the Pebble Developer Guides](https://developer.repebble.com/guides/user-interfaces/layers.md)
 (chapter "Window") for a conceptual overview of Window, the Window Stack and relevant code examples. 
## Modules

#### [ActionMenu](https://developer.repebble.com/docs/c/User_Interface/Window/ActionMenu.md)

&nbsp;

#### [NumberWindow](https://developer.repebble.com/docs/c/User_Interface/Window/NumberWindow.md)

A ready-made Window prompting the user to pick a number

## Function Documentation

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

Window \* window\_create(void)

Creates a new Window on the heap and initalizes it with the default values.

- Background color : `GColorWhite`

- Root layer's `update_proc` : function that fills the window's background using `background_color`.

- `click_config_provider` : `NULL`

- `window_handlers` : all `NULL`

#### Returns

A pointer to the window. `NULL` if the window could not be created

Window \* window\_create(void)

Creates a new Window on the heap and initalizes it with the default values.

- Background color : `GColorWhite`

- Root layer's `update_proc` : function that fills the window's background using `background_color`.

- `click_config_provider` : `NULL`

- `window_handlers` : all `NULL`

#### Returns

A pointer to the window. `NULL` if the window could not be created

Window \* window\_create(void)

Creates a new Window on the heap and initializes it with the default values.

- Background color : `GColorWhite`

- Root layer's `update_proc` : function that fills the window's background using `background_color`.

- `click_config_provider` : `NULL`

- `window_handlers` : all `NULL`

#### Returns

A pointer to the window. `NULL` if the window could not be created

void window\_destroy(Window \* window)

Destroys a Window previously created by window\_create.

void window\_set\_click\_config\_provider(Window \* window, [ClickConfigProvider](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ClickConfigProvider) click\_config\_provider)

Sets the click configuration provider callback function on the window. This will automatically setup the input handlers of the window as well to use the click recognizer subsystem.

#### Parameters
 window

The window for which to set the click config provider

 click\_config\_provider

The callback that will be called to configure the click recognizers with the window

#### See Also
[Clicks](https://developer.repebble.com/docs/c/User_Interface/Clicks.md)  
[ClickConfigProvider](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ClickConfigProvider)

void window\_set\_click\_config\_provider\_with\_context(Window \* window, [ClickConfigProvider](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ClickConfigProvider) click\_config\_provider, void \* context)

Same as [window\_set\_click\_config\_provider()](https://developer.repebble.com/docs/c/User_Interface/Window.md#window_set_click_config_provider), but will assign a custom context pointer (instead of the window pointer) that will be passed into the [ClickHandler](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ClickHandler) click event handlers.

#### Parameters
 window

The window for which to set the click config provider

 click\_config\_provider

The callback that will be called to configure the click recognizers with the window

 context

Pointer to application specific data that will be passed to the click configuration provider callback (defaults to the window).

#### See Also
[Clicks](https://developer.repebble.com/docs/c/User_Interface/Clicks.md)  
[window\_set\_click\_config\_provider](https://developer.repebble.com/docs/c/User_Interface/Window.md#window_set_click_config_provider)

[ClickConfigProvider](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ClickConfigProvider) window\_get\_click\_config\_provider(const Window \* window)

Gets the current click configuration provider of the window.

#### Parameters
 window

The window for which to get the click config provider

void \* window\_get\_click\_config\_context(Window \* window)

Gets the current click configuration provider context of the window.

#### Parameters
 window

The window for which to get the click config provider context

void window\_set\_window\_handlers(Window \* window, [WindowHandlers](https://developer.repebble.com/docs/c/User_Interface/Window.md#WindowHandlers) handlers)

Sets the window handlers of the window. These handlers get called e.g. when the user enters or leaves the window.

#### Parameters
 window

The window for which to set the window handlers

 handlers

The handlers for the specified window

#### See Also
[WindowHandlers](https://developer.repebble.com/docs/c/User_Interface/Window.md#WindowHandlers)

struct Layer \* window\_get\_root\_layer(const Window \* window)

Gets the root Layer of the window. The root layer is the layer at the bottom of the layer hierarchy for this window. It is the window's "canvas" if you will. By default, the root layer only draws a solid fill with the window's background color.

#### Parameters
 window

The window for which to get the root layer

#### Returns

The window's root layer

void window\_set\_background\_color(Window \* window, GColor background\_color)

Sets the background color of the window, which is drawn automatically by the root layer of the window.

#### Parameters
 window

The window for which to set the background color

 background\_color

The new background color

#### See Also
[window\_get\_root\_layer()](https://developer.repebble.com/docs/c/User_Interface/Window.md#window_get_root_layer)

bool window\_is\_loaded(Window \* window)

Gets whether the window has been loaded. If a window is loaded, its `.load` handler has been called (and the `.unload` handler has not been called since).

#### Parameters
 window

The window to query its loaded status

#### Returns

true if the window is currently loaded or false if not.

#### See Also
[WindowHandlers](https://developer.repebble.com/docs/c/User_Interface/Window.md#WindowHandlers)

void window\_set\_user\_data(Window \* window, void \* data)

Sets a pointer to developer-supplied data that the window uses, to provide a means to access the data at later times in one of the window event handlers.

#### Parameters
 window

The window for which to set the user data

 data

A pointer to user data.

#### See Also
[window\_get\_user\_data](https://developer.repebble.com/docs/c/User_Interface/Window.md#window_get_user_data)

void \* window\_get\_user\_data(const Window \* window)

Gets the pointer to developer-supplied data that was previously set using [window\_set\_user\_data()](https://developer.repebble.com/docs/c/User_Interface/Window.md#window_set_user_data).

#### Parameters
 window

The window for which to get the user data

#### See Also
[window\_set\_user\_data](https://developer.repebble.com/docs/c/User_Interface/Window.md#window_set_user_data)

void window\_single\_click\_subscribe([ButtonId](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ButtonId) button\_id, [ClickHandler](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ClickHandler) handler)

Subscribe to single click events.

##### Notes

Must be called from the [ClickConfigProvider](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ClickConfigProvider).

[window\_single\_click\_subscribe()](https://developer.repebble.com/docs/c/User_Interface/Window.md#window_single_click_subscribe) and [window\_single\_repeating\_click\_subscribe()](https://developer.repebble.com/docs/c/User_Interface/Window.md#window_single_repeating_click_subscribe) conflict, and cannot both be used on the same button.

When there is a multi\_click and/or long\_click setup, there will be a delay before the single click

#### Parameters
 button\_id

The button events to subscribe to.

 handler

The [ClickHandler](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ClickHandler) to fire on this event. handler will get fired. On the other hand, when there is no multi\_click nor long\_click setup, the single click handler will fire directly on button down.

#### See Also
[ButtonId](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ButtonId)  
[Clicks](https://developer.repebble.com/docs/c/User_Interface/Clicks.md)  
[window\_single\_repeating\_click\_subscribe](https://developer.repebble.com/docs/c/User_Interface/Window.md#window_single_repeating_click_subscribe)

void window\_single\_repeating\_click\_subscribe([ButtonId](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ButtonId) button\_id, [uint16\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint16_t) repeat\_interval\_ms, [ClickHandler](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ClickHandler) handler)

Subscribe to single click event, with a repeat interval. A single click is detected every time "repeat\_interval\_ms" has been reached.

##### Notes

Must be called from the [ClickConfigProvider](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ClickConfigProvider).

[window\_single\_click\_subscribe()](https://developer.repebble.com/docs/c/User_Interface/Window.md#window_single_click_subscribe) and [window\_single\_repeating\_click\_subscribe()](https://developer.repebble.com/docs/c/User_Interface/Window.md#window_single_repeating_click_subscribe) conflict, and cannot both be used on the same button.

The back button cannot be overridden with a repeating click.

#### Parameters
 button\_id

The button events to subscribe to.

 repeat\_interval\_ms

When holding down, how many milliseconds before the handler is fired again. A value of 0ms means "no repeat timer". The minimum is 30ms, and values below will be disregarded. If there is a long-click handler subscribed on this button, `repeat_interval_ms` will not be used.

 handler

The [ClickHandler](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ClickHandler) to fire on this event.

#### See Also
[window\_single\_click\_subscribe](https://developer.repebble.com/docs/c/User_Interface/Window.md#window_single_click_subscribe)

void window\_multi\_click\_subscribe([ButtonId](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ButtonId) button\_id, uint8\_t min\_clicks, uint8\_t max\_clicks, [uint16\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint16_t) timeout, bool last\_click\_only, [ClickHandler](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ClickHandler) handler)

Subscribe to multi click events.

##### Note

Must be called from the [ClickConfigProvider](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ClickConfigProvider).

#### Parameters
 button\_id

The button events to subscribe to.

 min\_clicks

Minimum number of clicks before handler is fired. Defaults to 2.

 max\_clicks

Maximum number of clicks after which the click counter is reset. A value of 0 means use "min" also as "max".

 timeout

The delay after which a sequence of clicks is considered finished, and the click counter is reset. A value of 0 means to use the system default 300ms.

 last\_click\_only

Defaults to false. When true, only the handler for the last multi-click is called.

 handler

The [ClickHandler](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ClickHandler) to fire on this event. Fired for multi-clicks, as "filtered" by the `last_click_only`, `min`, and `max` parameters.

void window\_long\_click\_subscribe([ButtonId](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ButtonId) button\_id, [uint16\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint16_t) delay\_ms, [ClickHandler](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ClickHandler) down\_handler, [ClickHandler](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ClickHandler) up\_handler)

Subscribe to long click events.

##### Notes

Must be called from the [ClickConfigProvider](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ClickConfigProvider).

The back button cannot be overridden with a long click.

#### Parameters
 button\_id

The button events to subscribe to.

 delay\_ms

Milliseconds after which "handler" is fired. A value of 0 means to use the system default 500ms.

 down\_handler

The [ClickHandler](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ClickHandler) to fire as soon as the button has been held for `delay_ms`. This may be NULL to have no down handler.

 up\_handler

The [ClickHandler](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ClickHandler) to fire on the release of a long click. This may be NULL to have no up handler.

void window\_raw\_click\_subscribe([ButtonId](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ButtonId) button\_id, [ClickHandler](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ClickHandler) down\_handler, [ClickHandler](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ClickHandler) up\_handler, void \* context)

Subscribe to raw click events.

##### Notes

Must be called from within the [ClickConfigProvider](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ClickConfigProvider).

The back button cannot be overridden with a raw click.

#### Parameters
 button\_id

The button events to subscribe to.

 down\_handler

The [ClickHandler](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ClickHandler) to fire as soon as the button has been pressed. This may be NULL to have no down handler.

 up\_handler

The [ClickHandler](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ClickHandler) to fire on the release of the button. This may be NULL to have no up handler.

 context

If this context is not NULL, it will override the general context.

void window\_set\_click\_context([ButtonId](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ButtonId) button\_id, void \* context)

Set the context that will be passed to handlers for the given button's events. By default the context passed to handlers is equal to the [ClickConfigProvider](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ClickConfigProvider) context (defaults to the window).

##### Note

Must be called from within the [ClickConfigProvider](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ClickConfigProvider).

#### Parameters
 button\_id

The button to set the context for.

 context

Set the context that will be passed to handlers for the given button's events.

void window\_attach\_recognizer(Window \* window, Recognizer \* recognizer)

Attach a recognizer to the window.

#### Parameters
 window

[Window](https://developer.repebble.com/docs/c/User_Interface/Window.md) to which to attach the [Gesture Recognizers](https://developer.repebble.com/docs/c/User_Interface/Gesture_Recognizers.md)

 recognizer

[Gesture Recognizers](https://developer.repebble.com/docs/c/User_Interface/Gesture_Recognizers.md) to attach

void window\_detach\_recognizer(Window \* window, Recognizer \* recognizer)

Detach a recognizer from the window.

#### Parameters
 window

[Window](https://developer.repebble.com/docs/c/User_Interface/Window.md) from which to detach the [Gesture Recognizers](https://developer.repebble.com/docs/c/User_Interface/Gesture_Recognizers.md)

 recognizer

[Gesture Recognizers](https://developer.repebble.com/docs/c/User_Interface/Gesture_Recognizers.md) to detach

void window\_set\_touch\_bridge\_disabled(Window \* window, bool disabled)

Disable the system touch-navigation bridge for a window. With the bridge disabled the system recognizer set fails on Touchdown for this window, handing every touch to the recognizers the app attached, so an app can take over touch input instead of the built-in button emulation.

#### Parameters
 window

[Window](https://developer.repebble.com/docs/c/User_Interface/Window.md) to configure

 disabled

true to disable the bridge for this window

## Data Structure Documentation

struct WindowHandlers

[WindowHandlers](https://developer.repebble.com/docs/c/User_Interface/Window.md#WindowHandlers) These handlers are called by the [Window Stack](https://developer.repebble.com/docs/c/User_Interface/Window_Stack.md) as windows get pushed on / popped. All these handlers use [WindowHandler](https://developer.repebble.com/docs/c/User_Interface/Window.md#WindowHandler) as their function signature.

#### Data Fields
[WindowHandler](https://developer.repebble.com/docs/c/User_Interface/Window.md#WindowHandler) load

Called when the window is pushed to the screen when it's not loaded. This is a good moment to do the layout of the window.

[WindowHandler](https://developer.repebble.com/docs/c/User_Interface/Window.md#WindowHandler) appear

Called when the window comes on the screen (again). E.g. when second-top-most window gets revealed (again) after popping the top-most window, but also when the window is pushed for the first time. This is a good moment to start timers related to the window, or reset the UI, etc.

[WindowHandler](https://developer.repebble.com/docs/c/User_Interface/Window.md#WindowHandler) disappear

Called when the window leaves the screen, e.g. when another window is pushed, or this window is popped. Good moment to stop timers related to the window.

[WindowHandler](https://developer.repebble.com/docs/c/User_Interface/Window.md#WindowHandler) unload

Called when the window is deinited, but could be used in the future to free resources bound to windows that are not on screen.

#### See Also
[window\_set\_window\_handlers()](https://developer.repebble.com/docs/c/User_Interface/Window.md#window_set_window_handlers)  
[Window Stack](https://developer.repebble.com/docs/c/User_Interface/Window_Stack.md)

## Typedef Documentation

 typedef struct Window Window

 typedef void(\* WindowHandler)(struct Window \*window) 

Function signature for a handler that deals with transition events of a window.

#### See Also
[WindowHandlers](https://developer.repebble.com/docs/c/User_Interface/Window.md#WindowHandlers)  
[window\_set\_window\_handlers()](https://developer.repebble.com/docs/c/User_Interface/Window.md#window_set_window_handlers)


---


---

# Window Stack

Source: https://developer.repebble.com/docs/c/User_Interface/Window_Stack/

The multiple window manager

In Pebble OS, the window stack serves as the global manager of what window is presented, ensuring that input events are forwarded to the topmost window. The navigation model of Pebble centers on the concept of a vertical “stack” of windows, similar to mobile app interactions.

In working with the Window Stack API, the basic operations include push and pop. When an app wants to display a new window, it pushes a new window onto the stack. This appears like a window sliding in from the right. As an app is closed, the window is popped off the stack and disappears.

For more complicated operations, involving multiple windows, you can determine which windows reside on the stack, using [window\_stack\_contains\_window()](https://developer.repebble.com/docs/c/User_Interface/Window_Stack.md#window_stack_contains_window) and remove any specific window, using [window\_stack\_remove()](https://developer.repebble.com/docs/c/User_Interface/Window_Stack.md#window_stack_remove).

Refer to the

[User Interface Layers chapter in the Pebble Developer Guides](https://developer.repebble.com/guides/user-interfaces/layers.md)
 (chapter "Window Stack") for a conceptual overview of the window stack and relevant code examples. 

Also see the [WindowHandlers](https://developer.repebble.com/docs/c/User_Interface/Window.md#WindowHandlers) of a [Window](https://developer.repebble.com/docs/c/User_Interface/Window.md) for the callbacks that can be added to a window in order to act upon window stack transitions.

## Function Documentation

void window\_stack\_push(Window \* window, bool animated)

Pushes the given window on the window navigation stack, on top of the current topmost window of the app.

#### Parameters
 window

The window to push on top

 animated

Pass in `true` to animate the push using a sliding animation, or `false` to skip the animation.

Window \* window\_stack\_pop(bool animated)

Pops the topmost window on the navigation stack.

#### Parameters
 animated

See [window\_stack\_remove()](https://developer.repebble.com/docs/c/User_Interface/Window_Stack.md#window_stack_remove)

#### Returns

The window that is popped, or NULL if there are no windows to pop.

void window\_stack\_pop\_all(const bool animated)

Pops all windows. See [window\_stack\_remove()](https://developer.repebble.com/docs/c/User_Interface/Window_Stack.md#window_stack_remove) for a description of the `animated` parameter and notes.

bool window\_stack\_remove(Window \* window, bool animated)

Removes a given window from the window stack that belongs to the app task.

##### Note

If there are no windows for the app left on the stack, the app will be killed by the system, shortly. To avoid this, make sure to push another window shortly after or before removing the last window.

#### Parameters
 window

The window to remove. If the window is NULL or if it is not on the stack, this function is a no-op.

 animated

Pass in `true` to animate the removal of the window using a side-to-side sliding animation to reveal the next window. This is only used in case the window happens to be on top of the window stack (thus visible).

#### Returns

True if window was successfully removed, false otherwise.

Window \* window\_stack\_get\_top\_window(void)

Gets the topmost window on the stack that belongs to the app.

#### Returns

The topmost window on the stack that belongs to the app or NULL if no app window could be found.

bool window\_stack\_contains\_window(Window \* window)

Checks if the window is on the window stack.

#### Parameters
 window

The window to look for on the window stack

#### Returns

true if the window is currently on the window stack.


---


---

# PBBitmap Class Reference

Source: https://developer.repebble.com/docs/pebblekit-ios/Classes/PBBitmap/

| Inherits from | NSObject |
| Declared in | PBBitmap.h |

## Overview

Helper class to convert a UIImage to Pebble bitmap pixel data and GBitmap metadata. Refer to the documentation of Pebble’s native watch app SDK on the GBitmap format.

### pixelData

The pixel data of the bitmap. This corresponds to the data as pointed to by GBitmap’s `addr` field.

`@property (nonatomic, readonly, strong) NSData *pixelData`

#### Declared In

`PBBitmap.h`

### rowSizeBytes

The number of bytes per row. Always a multiple of 4 bytes.

`@property (nonatomic, readonly, assign) uint16_t rowSizeBytes`

#### Declared In

`PBBitmap.h`

### infoFlags

Bitfield of metadata flags. This corresponds to GBitmap’s `info_flags` field.

`@property (nonatomic, readonly, assign) uint16_t infoFlags`

#### Declared In

`PBBitmap.h`

### bounds

The box of bits inside [`pixelData`](#//api/name/pixelData), that contains the actual image data to use. This corresponds to GBitmap’s `bounds` field.

`@property (nonatomic, readonly, assign) GRect bounds`

#### Declared In

`PBBitmap.h`

### +&nbsp;pebbleBitmapWithUIImage:

Factory method to create a PBBitmap from a UIImage instance.

`+ (PBBitmap *)pebbleBitmapWithUIImage:(UIImage *)image`

#### Parameters
_image_The UIImage from which to create the PBBitmap

#### Declared In

`PBBitmap.h`


---


---

# Display and graphics

Source: https://developer.repebble.com/pebbleos/docs/drivers/graphics/

Displays and the panels behind them, their backlight and 2D acceleration.

- [Display](https://developer.repebble.com/pebbleos/docs/drivers/display.md)
- [Display bridge](https://developer.repebble.com/pebbleos/docs/drivers/display_bridge.md)
- [Panel](https://developer.repebble.com/pebbleos/docs/drivers/panel.md)
- [Backlight](https://developer.repebble.com/pebbleos/docs/drivers/backlight.md)
- [LED](https://developer.repebble.com/pebbleos/docs/drivers/led.md)
- [GPU](https://developer.repebble.com/pebbleos/docs/drivers/gpu.md)

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/drivers/graphics.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/drivers/graphics.md).


---


---

# Bitmap resources (PBI)

Source: https://developer.repebble.com/pebbleos/docs/reference/formats/pbi/

PBI is the raw bitmap format used for image resources and `GBitmap` data. The authoritative description is the Doxygen block in `pebble/applib/graphics/gbitmap_pbi.h`; files are produced by `tools/bitmapgen.py` (shipped in the app SDK) and loaded by `gbitmap_init_with_data()` in `pebble/applib/graphics/gbitmap.c`. The `info_flags` bit layout is `BitmapInfo` in `pebble/applib/graphics/gtypes.h`.

A PBI file is a 12-byte header, then pixel data, then (for palettized formats) the palette. All multi-byte fields are little-endian:

| 

Offset

 | 

Field

 | 

Type

 | 

Notes

 |
| --- | --- | --- | --- |
| 

0

 | 

`row_size_bytes`

 | 

`uint16_t`

 | 

row stride

 |
| 

2

 | 

`info_flags`

 | 

`uint16_t`

 | 

see below

 |
| 

4

 | 

origin

 | 

4 bytes

 | 

legacy; ignored by the firmware

 |
| 

8

 | 

`width`

 | 

`uint16_t`

 | 

 |
| 

10

 | 

`height`

 | 

`uint16_t`

 | 

 |
| 

12

 | 

pixel data

 | 

 | 

`row_size_bytes × height` bytes

 |
| 

…

 | 

palette

 | 

 | 

ARGB8 entries; palettized formats only

 |

`info_flags`:

- bit 0: heap-allocated flag; always 0 in files

- bits 1–3: pixel format (below)

- bit 4: palette-heap-allocated flag; always 0 in files

- bits 5–11: reserved

- bits 12–15: file version, currently 1 (version 0 files are 2.x-era 1-bit bitmaps without a format field)

## Pixel formats

| 

Value

 | 

Format

 | 

Bits/pixel

 | 

Row stride

 |
| --- | --- | --- | --- |
| 

0

 | 

`GBitmapFormat1Bit`

 | 

1

 | 

word-aligned: `((width + 31) / 32) × 4`

 |
| 

1

 | 

`GBitmapFormat8Bit`

 | 

8

 | 

`width`

 |
| 

2

 | 

`GBitmapFormat1BitPalette`

 | 

1

 | 

byte-aligned: `ceil(width / 8)`

 |
| 

3

 | 

`GBitmapFormat2BitPalette`

 | 

2

 | 

byte-aligned: `ceil(width / 4)`

 |
| 

4

 | 

`GBitmapFormat4BitPalette`

 | 

4

 | 

byte-aligned: `ceil(width / 2)`

 |

(`GBitmapFormat8BitCircular` exists in the firmware for the round framebuffer but never appears in PBI files.)

- **1Bit** : 1 = white, 0 = black; pixels packed LSB-first within each 32-bit word; padding bits are ignored.

- **8Bit** : one `GColor8` (ARGB8, 2 bits per channel) byte per pixel.

- **Palettized** : pixels are palette indices, packed MSB-first within each byte. The palette follows the pixel data and holds exactly 2^bpp ARGB8 entries (2, 4 or 16); the SDK tooling reduces images to the smallest bit depth that covers the colors used.

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/reference/formats/pbi.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/reference/formats/pbi.md).


---


---

# Draw commands (PDC)

Source: https://developer.repebble.com/pebbleos/docs/reference/formats/pdc/

Pebble Draw Commands are the vector-graphics format behind `GDrawCommand`: an image (`.pdc` / PDCI) or animation sequence (PDCS) of stroke/fill commands rendered at runtime. The packed structs and file magics are defined in `pebble/applib/graphics/gdraw_command_private.h`; files are generated from SVG or JSON by `tools/generate_pdcs/` (the serializers and format docstring live in `tools/generate_pdcs/pebble_commands.py`), and `tools/pdc2png` renders them back to PNG. All multi-byte fields are little-endian.

## Draw command

| 

Field

 | 

Type

 | 

Notes

 |
| --- | --- | --- |
| 

type

 | 

`uint8_t`

 | 

1 = path, 2 = circle, 3 = precise path (0 = invalid)

 |
| 

flags

 | 

`uint8_t`

 | 

bit 0: hidden; bits 1–7 reserved

 |
| 

stroke color

 | 

`uint8_t`

 | 

ARGB8

 |
| 

stroke width

 | 

`uint8_t`

 | 

 |
| 

fill color

 | 

`uint8_t`

 | 

ARGB8

 |
| 

path: open

 | 

`uint8_t` ×2

 | 

1 = open path, 0 = closed; second byte unused

 |
| 

circle: radius

 | 

`uint16_t`

 | 

(shares the two bytes above)

 |
| 

num\_points

 | 

`uint16_t`

 | 

1 for circles

 |
| 

points

 | 

`int16_t` ×2 each

 | 

x, y per point

 |

Path points are whole pixels; precise-path points are 13.3 fixed-point (eighths of a pixel). A command list is a `uint16_t` command count followed by that many commands.

## Coordinate grid

The SVG converters translate input coordinates by (-0.5, -0.5) and round, so source coordinates must sit on the half-pixel grid: multiples of 0.5 px for paths and circles, 0.125 px (1/8) for precise paths. Off-grid points are snapped to the nearest supported coordinate and flagged (`convert_to_pebble_coordinates` in `tools/generate_pdcs/pebble_commands.py` and the annotation emitted by `tools/libs/pblconvert/pblconvert/svg2pdc/pdc.py`).

## File containers

**PDCI (image)**:

| 

Field

 | 

Type

 |
| --- | --- |
| 

magic

 | 

`"PDCI"`

 |
| 

payload size

 | 

`uint32_t`

 |
| 

version

 | 

`uint8_t` (currently 1)

 |
| 

reserved

 | 

`uint8_t`

 |
| 

view-box width, height

 | 

`int16_t` ×2

 |
| 

command list

 | 

 |

**PDCS (sequence)** replaces the command list with animation frames:

| 

Field

 | 

Type

 |
| --- | --- |
| 

magic

 | 

`"PDCS"`

 |
| 

payload size

 | 

`uint32_t`

 |
| 

version, reserved, view-box

 | 

as PDCI

 |
| 

play count

 | 

`uint16_t`

 |
| 

frame count

 | 

`uint16_t`

 |
| 

frames

 | 

`uint16_t` duration (ms) + command list, each

 |

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/reference/formats/pdc.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/reference/formats/pdc.md).


---


---

# Font resources (PBF)

Source: https://developer.repebble.com/pebbleos/docs/reference/formats/font/

Fonts ship in firmware resources as binary PBF files, generated from TTF input by `tools/font/fontgen.py` and parsed at runtime by `pebble/applib/graphics/text_resources.c`. The on-disk structs live in `pebble/applib/fonts/fonts_private.h` and `pebble/applib/graphics/text_resources.h`; `tools/font/` also contains standalone readers (`dump_font.py`, `pbf_extract.py`, `pbf_repack.py`).

A PBF file is four consecutive sections, all multi-byte fields little-endian:

1. `FontInfo` header

2. hash table

3. offset tables

4. glyph table

## Installed language packs

System fonts consult their selected pack’s extension, then the other installed packs in slot order when a glyph is missing, before using the system fallback font or missing-glyph box. Font resources are read on demand; changing a pack or the selected language invalidates cached font metadata and glyphs. Custom app fonts keep their own glyphs and the existing system fallback behavior. Installing and selecting packs is described in [Language pack management](https://developer.repebble.com/pebbleos/docs/reference/language-packs.md).

## FontInfo header

“FontInfo” is the generator’s name for the on-disk header; the firmware calls the struct `FontMetaDataV3` (`FontInfo` in `fonts_private.h` is an unrelated runtime struct).

| 

Field

 | 

Type

 | 

Since

 | 

Notes

 |
| --- | --- | --- | --- |
| 

`version`

 | 

`uint8_t`

 | 

v1

 | 

1, 2 or 3

 |
| 

`max_height`

 | 

`uint8_t`

 | 

v1

 | 

tallest glyph in the font

 |
| 

`number_of_glyphs`

 | 

`uint16_t`

 | 

v1

 | 

 |
| 

`wildcard_codepoint`

 | 

`uint16_t`

 | 

v1

 | 

rendered for missing glyphs; default U+25AF

 |
| 

`hash_table_size`

 | 

`uint8_t`

 | 

v2

 | 

bucket count; the generator always writes 255

 |
| 

`codepoint_bytes`

 | 

`uint8_t`

 | 

v2

 | 

2, or 4 if any codepoint exceeds U+FFFF

 |
| 

`size`

 | 

`uint8_t`

 | 

v3

 | 

size of this header (10), for future extension

 |
| 

`features`

 | 

`uint8_t`

 | 

v3

 | 

see below

 |

`features` bits (`FEATURE_OFFSET_16` / `FEATURE_RLE4` in `fonts_private.h`):

- bit 0: glyph-table offsets are `uint16_t` if set, `uint32_t` if clear. The generator sets it when the glyph table fits in 64 KiB.

- bit 1: glyph bitmaps are RLE4-compressed if set, plain bitmaps if clear.

- bit 2: glyphs are color glyphs (see Color glyphs below). Cannot be combined with bit 1, and only loads on color displays.

- bits 3–7: reserved.

## Hash table

`hash_table_size` entries of 4 bytes each (`FontHashTableEntry`): `uint8_t hash`, `uint8_t count`, `uint16_t offset`. A codepoint hashes to bucket `codepoint % hash_table_size`; `offset` is the byte offset of the bucket’s entries within the offset-tables section, and `count` is the number of entries there (collisions are chained contiguously, at most 128 entries per bucket).

## Offset tables

Each bucket is a run of `{codepoint, glyph_offset}` entries, sorted by codepoint so the firmware can binary-search. Field widths vary per file: codepoints are 2 or 4 bytes (`codepoint_bytes`), glyph offsets 2 or 4 bytes (`features` bit 0), giving entry sizes of 4–8 bytes (`OffsetTableEntry_2_2` … `_4_4` in `text_resources.h`).

## Glyph table

The table begins with one 32-bit zero word, so offset 0 means “glyph not present”. Offsets are byte offsets from the start of the glyph table (version 1 counted 32-bit words instead). Glyphs are deduplicated: several codepoints may share one glyph offset.

Each glyph is a packed 5-byte header (`GlyphHeaderData`) followed immediately by bitmap data:

| 

Field

 | 

Type

 |
| --- | --- |
| 

`width`

 | 

`uint8_t`

 |
| 

`height`

 | 

`uint8_t`

 |
| 

`left_offset`

 | 

`int8_t`

 |
| 

`top_offset`

 | 

`int8_t`

 |
| 

`horiz_advance`

 | 

`int8_t`

 |

With RLE4 enabled, the `height` byte instead stores the number of RLE units (the decoder recovers the height from the decompressed size). Version 1 used a different 8-byte header (`GlyphHeaderDataV1`).

Bitmap data is 1 bit per pixel: rows are concatenated unaligned into one continuous bit stream, packed LSB-first into 32-bit words and zero-padded to a multiple of 4 bytes.

RLE4 compression is a stream of 4-bit units, two per byte (low nibble first): each unit is `[symbol:1][length:3]`, emitting `length + 1` (1–8) copies of the symbol bit. An odd number of units is padded with a `(0,1)` unit, and the stream is zero-padded to a multiple of 4 bytes. The firmware decompresses in place in the glyph cache; the generator verifies at build time that every glyph is in-place decodable. The decoder-side description lives in `text_resources.c`.

## Color glyphs

With `features` bit 2 set, `height` in the glyph header is always the height, and the 1-bit bitmap is replaced by a color body:

| 

Field

 | 

Type

 | 

Notes

 |
| --- | --- | --- |
| 

`encoding`

 | 

`uint8_t`

 | 

bits 0–1: log2 of bpp (1/2/4/8), bits 2–3: mode

 |
| 

`palette_size`

 | 

`uint8_t`

 | 

0–16

 |
| 

`data_len`

 | 

`uint16_t`

 | 

bytes of `data`

 |
| 

`palette`

 | 

`GColor8[palette_size]`

 | 

ARGB2222, alpha 0 = transparent

 |
| 

`data`

 | 

`uint8_t[data_len]`

 | 

pixels, see mode

 |

Modes:

- 0, raw: rows of `bpp`-bit palette indices, MSB-first, each row padded to a byte. With 8 bpp there is no palette and each byte is a `GColor8`.

- 1, RLE: one byte per run, high nibble `run - 1` (1–16 pixels), low nibble the palette index. Runs continue across rows.

- 2, tinted: raw 1 bpp coverage with no palette; set pixels are drawn in the text color, like a regular glyph.

The body is zero-padded to a multiple of 4 bytes. The firmware streams it from the resource while drawing instead of caching it, so glyph size is not bound by the glyph cache. `tools/font/pbf_color.py` implements the encoding; `pbf_extract.py` and `pbf_repack.py` round-trip color fonts through RGBA PNGs.

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/reference/formats/font.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/reference/formats/font.md).


---


---

# Backlight: Brightness and color

Source: https://developer.repebble.com/pebbleos/docs/samples/drivers/backlight/

This sample ramps the backlight from off to full brightness and back in steps of 5, then, at full brightness, sets it to red, green, blue and white. A backlight without color refuses colors with `-ENOTSUP`, and the sample says so. It turns the backlight off at the end.

On a watch, the screen lights up and fades out. The emulator shows the backlight on its window.

Run:

`pbl samples samples/drivers/backlight`

Boards:

every board

## Sources

src/main.c

```
#include \<errno.h\>#include \<stdint.h\>#include \<stdio.h\>#include \<pbl/drivers/backlight.h\>#include \<pbl/kernel/delay.h\>#define STEP 5#define STEP\_MS 50static int prv\_set(uint8\_t brightness) {int ret;ret = pbl\_backlight\_set\_brightness(BACKLIGHT, brightness);if (ret != 0) {fprintf(stderr, "backlight: set to %d failed (%d)\n", brightness, ret);}return ret;}static int prv\_ramp(int from, int to) {int step = from \< to ? STEP : -STEP;int ret;for (int b = from; b != to + step; b += step) {ret = prv\_set((uint8\_t)b);if (ret != 0) {return ret;}pbl\_sleep\_ms(STEP\_MS);}return 0;}int main(void) {static const uint32\_t colors[] = {BACKLIGHT\_COLOR\_RED, BACKLIGHT\_COLOR\_GREEN, BACKLIGHT\_COLOR\_BLUE, BACKLIGHT\_COLOR\_WHITE};int ret;/\* Brightness goes from 0 (off) to PBL\_BACKLIGHT\_BRIGHTNESS\_MAX. \*/ret = prv\_ramp(0, PBL\_BACKLIGHT\_BRIGHTNESS\_MAX);if (ret != 0) {return ret;}printf("backlight: ramped up to %d\n", PBL\_BACKLIGHT\_BRIGHTNESS\_MAX);ret = prv\_ramp(PBL\_BACKLIGHT\_BRIGHTNESS\_MAX, 0);if (ret != 0) {return ret;}printf("backlight: ramped down to 0\n");ret = prv\_set(PBL\_BACKLIGHT\_BRIGHTNESS\_MAX);if (ret != 0) {return ret;}/\* Backlights without color refuse it with -ENOTSUP. \*/for (unsigned int i = 0; i \< sizeof(colors) / sizeof(colors[0]); i++) {ret = pbl\_backlight\_set\_color(BACKLIGHT, colors[i]);if (ret == -ENOTSUP) {printf("backlight: no color\n");break;} else if (ret != 0) {fprintf(stderr, "backlight: color failed (%d)\n", ret);return ret;}printf("backlight: color 0x%x\n", (unsigned int)pbl\_backlight\_get\_color(BACKLIGHT));pbl\_sleep\_ms(500);}ret = prv\_set(0);if (ret != 0) {return ret;}printf("backlight: off\n");printf("Sample done\n");return 0;}
```

## Output

```
backlight: ramped up to 100
backlight: ramped down to 0
backlight: (no color|color 0xff0000)
backlight: off
Sample done
```

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/samples/drivers/backlight.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/samples/drivers/backlight.md).


---


---

# LVGL: Music player

Source: https://developer.repebble.com/pebbleos/docs/samples/third_party/lvgl/music/

This sample runs the music player demo that comes with [LVGL](https://developer.repebble.com/pebbleos/docs/third_party/lvgl.md): a screen full of artwork, text and an animated spectrum that plays by itself and follows the touchscreen. It enables the demo and the fonts it uses with LVGL’s own options in its `prj.conf`, and what the board needs, such as its GPU, in `boards/<board>.conf`.

Unlike the other samples it does not end.

Run:

`pbl samples samples/third_party/lvgl/music`

Boards:

every board

## Sources

src/main.c

```
#include \<stdio.h\>#include \<pbl/kernel/delay.h\>#include \<demos/lv\_demos.h\>#include \<pbl\_lvgl.h\>int main(void) {int ret;ret = pbl\_lvgl\_init();if (ret != 0) {fprintf(stderr, "lvgl: init failed (%d)\n", ret);return ret;}/\* The demos come with LVGL, each enabled by its CONFIG\_LV\_USE\_DEMO\_\* option. \*/lv\_demo\_music();printf("lvgl: music player on %dx%d\n",(int)lv\_display\_get\_horizontal\_resolution(pbl\_lvgl\_get\_display()),(int)lv\_display\_get\_vertical\_resolution(pbl\_lvgl\_get\_display()));while (true) {pbl\_sleep\_ms(lv\_timer\_handler());}}
```

## Output

```
lvgl: music player on \d+x\d+
```

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/samples/third\_party/lvgl/music.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/samples/third_party/lvgl/music.md).


---


---

# Gpath Svg

Source: https://developer.repebble.com/community/tools/gpath-svg/

Convert standard SVG files to a Pebble GPathInfo array that can be drawn with `gpath_draw_filled` or `gpath_draw_outline`.


---


---

# Sublime Text Package

Source: https://developer.repebble.com/community/tools/sublime-text-package/

Sublime Text plugin with SDK completions and commands.

Compatible with SDK Version 2.7

## Super simple installation

Using [Sublime Package Control](http://sublime.wbond.net) you can search for Pebble and install directly from Sublime.

## Commands

1. `build`
2. `clean`
3. `install`
4. `screenshot`
5. `ping`


---


---

# Color Select Lib

Source: https://developer.repebble.com/community/libraries/color-select-lib/

## Description

This library opens a seperate window for color selections. Useful for converting existing apps to color.

## Usage

#### 1. Add color\_sel\_lib.h and color\_sel\_lib.c to your Pebble project.

```
#include "color\_sel\_lib.h"
```

#### 2. Define a handler to use the selected color:

```
void handle\_CS\_close(int color\_argb) {GColor color = (GColor){.argb = color\_argb};// Do something// or use directlytext\_layer\_set\_background\_color(text\_layer\_name, (GColor){.argb = color\_argb});}
```

#### 3. Create the window and show it:

```
CSWindow \* myCSWindow = cswindow\_create(default\_color, false, (CSCloseHandler)handle\_CS\_close);cswindow\_show(myCSWindow, true);
```

| Parameter | Description |
| --- | --- |
| **default\_color** | The default color that the window will try to match. |
| **full\_palette** | true to use all 64 color, false to use a subset of 11 main colors. The user can switch between the two palettes by holding the select button. |
| **closeHandler** | The CSCloseHandler to fire when the keyboard closes. |


---


---

# Effect Layer

Source: https://developer.repebble.com/community/libraries/effect-layer/

EffectLayer is a visual effect layer for Pebble Smartwatch. User places the layer over screen at set coordinates and special effects are applied to that area of the screen. Effects work both on Aplite/Classic Pebble and Basalt/Pebble time unless specified (e.g. Blur works only on Basalt)

To use the library place the source files in your SRC directory and add #include "effect\_layer.h" to your source. EffectLayer library is implemented in efficient pay-to-play way so only effects that you actually use get compiled into your binary.

Currently supported effects:

- Invert
- Invert b/w only
- Invert brightness, preserve hue
- Vertical Mirror
- Horizontal Mirror
- Rotate 90 degrees (counter- or clock-wise)
- Blur
- Zoom
- Lens
- Mask
- FPS
- Shadow
- Outline
- effect\_colorize
- effect\_colorswap

![Inverter](http://i.imgur.com/6t9r3qa.gif "Inverter") ![Bitmap Mask](http://i.imgur.com/JspSsx1.gif "Bitmap Mask") ![Text Mask](http://i.imgur.com/EdKu49w.png "Text Mask")


---


---

# Gbitmap Colour Palette Manipulator

Source: https://developer.repebble.com/community/libraries/gbitmap-colour-palette-manipulator/

This library was created in order to manipulate the color palettes of [gbitmaps](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GBitmap "GBitmap") at runtime. It will be useful if you are trying to adapt your black and white pebble app and app icons for Pebble Time (colors).

Instead of including resources for each color of an image/icon, you can just change its color palette with this library.

The library includes a sample project which loads a picture and spits out its color palette. You can then decide which colors to replace.

#### Before You Start.

Ensure that your resources are of type `pbi8` or `png` in your `appinfo.json` file.

Black and White images must be of type `pbi8` or they will be imported as 1 bit non paletized images. Resources of type `pbi` will not work since they do not have a color palette.

```
"resources": {"media": [{"file": "images/android\_bw.png","name": "IMAGE\_ANDROID","type": "pbi8"},{"file": "images/star.png","name": "IMAGE\_STAR","type": "png"}]}
```

The following library calls are available:

```
char\* get\_gbitmapformat\_text(GBitmapFormat format);
```

This function will return the GBitmapFormat text for the given GBitmapFormat.

```
char\* get\_gcolor\_text(GColor m\_color);
```

This function will return the text of the given GColor (ex: "GColorDukeBlue")

```
bool gbitmap\_color\_palette\_contains\_color(GColor m\_color, GBitmap \*im);
```

This function will return true if the provided gbitmap contains the specified color. False otherwise.

```
void spit\_gbitmap\_color\_palette(GBitmap \*im);
```

This function will spit out the number of colors in a gbitmap and will list which colors it contains. This is one of the most important functions in this library since you'll want to pass your gbitmap to it the first time in order to determine which colors it contains; which you'll use in the next function.

```
void gbitmap\_fill\_all\_except(GColor color\_to\_not\_change, GColor fill\_color, bool fill\_gcolorclear, GBitmap \*im, BitmapLayer \*bml);
```

This function will replace all colors in the gbitmap's palette except for the color your specify not to change. Tip: Very useful for filling the background color of a icon. I use this before setting a new icon color to clean up any stray colors, leaving only the background color and icon color. Pass NULL to \*bml if you do not want to update a BitmapLayer (useful for gbitmaps on your action bar). Allows you to set whether you want GColorClear to be replaced with the fill color.

```
void replace\_gbitmap\_color(GColor color\_to\_replace, GColor replace\_with\_color, GBitmap \*im, BitmapLayer \*bml);
```

This is function allows you to pass in a gbitmap, the color you want to replace and the target color. You also pass your BitmapLayer to this function so that it can automatically be marked dirty. This is an all in one function; it replaces the specified color and automatically updates the BitmapLayer. Pass NULL to \*bml if you do not want to update a BitmapLayer (useful for gbitmaps on your action bar).

**Including the library in your project**

- 1) Copy `gbitmap_color_palette_manipulator.c` and `gbitmap_color_palette_manipulator.h` into your project.
- 2) Include the following at the top of your C file `#include "gbitmap_color_palette_manipulator.h"`.
- 3) Use the functions you require.
- 4) IMPORTANT: Comment out `#define SHOW_APP_LOGS` when deploying your production app. Otherwise, calls to the library will be slowed down by redundant text display function calls while the app is running on your user's devices.

**Example uses**

**Cleaning up Black and White images for better color manipulation.** This will set all palette entries to White except for the Black of your image/icon: - 1) Ensure that the Black and White image is of resource type `pbi8` in your `appinfo.json` file. - 2) Create the gbitmap from resource. - 3) Perform the following function call on the gbitmap `gbitmap_fill_all_except(GColorBlack, GColorWhite, true, your_gbitmap, NULL);` - 4) The gbitmap now has a palette that contains only Black (for the icon) and White (as the icon background). You can now manipulate the palette of this gbitmap more efficiently.

Credits: I'd like to thank @gregoiresage and @ron064 for their contributions to the library.


---


---

# Toastlayer

Source: https://developer.repebble.com/community/libraries/toastlayer/

## Description

ToastLayer UI element for showing a time-limited notification within your app. Use just like a normal [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer"), such as [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer") or [`MenuLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md "MenuLayer").

## Instructions

1. Copy `ToastLayer.c` and `ToastLayer.h` into your project's `src` directory.
2. Include in your C file with `#include "ToastLayer.h"`
3. Create a ToastLayer with `toast_layer_create()`.
4. Pop up the toast notification when desired with `toast_layer_show()`.
5. The toast will slide out of view when the duration has elapsed. Use `toast_layer_hide()` to hide early.


---


---

# Unifying bitmap resources

Source: https://developer.repebble.com/blog/2015/12/02/Bitmap-Resources/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 02 December 2015
- [Katharine Berry](https://developer.repebble.com/blog/authors/katharine/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/)
- [Comments](https://developer.repebble.com/blog/2015/12/02/Bitmap-Resources.md#comments)

With the upcoming release of firmware 3.8 on Pebble and Pebble Steel, and the associated SDK 3.8, we have decided to redesign how image resources work in Pebble apps.

## Why change?

First, some history: when SDK 1 was originally released, and continuing up to SDK 2.9, there was a single image type, `png`. A `png` resource would take a PNG as input and spit out a custom, uncompressed, 1-bit-per-pixel image format we called "pbi". This was the only bitmap format Pebble supported, and life was simple.

With the release of SDK 3.0, we added firmware support for a new image format: PNG (with some restrictions). This enabled Pebble to directly read compressed images, and those images could be 1-bit, 2-bit, 4-bit or 8-bit palettised. The existing `png` resource type was changed to produce these images instead of the old PBI format, and everyone had smaller image resources.

Unfortunately, "png" isn't the best option for all cases. The old 1-bit format supported some [compositing operations](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GCompOp "GCompOp") that other image formats do not support. We added the `pbi` format to achieve this legacy behavior. Additionally, PNG decompression isn't free: loading a PNG resource requires enough memory to hold the compressed image, the uncompressed image, and some scratch space. This was often offset by the benefits of palettised images with fewer bits per pixel, but sometimes it didn't fit. We added `pbi8`, which produced 8-bit-per-pixel PBI images. This still left it impossible to generate a palettized PBI, even though the format does exist.

As a further complication, since SDK 1 and continuing through the present day, `pbi` (and `pbi8`) images have cropped transparent borders around the outside. However, `png` images (as of SDK 3) do _not_ crop like this. The cropping behavior was originally a bug, and is generally undesirable, but must be maintained for backwards compatibility.

There is one additional exception to all of this: until SDK 3.8, the Aplite platform still interprets `png` to mean `pbi`. It also interprets `pbi8` to mean `pbi`. When we built the 3.8 SDK, we changed `png` to really mean `png` on Aplite. Unfortunately, the more limited memory of the Aplite platform meant that these PNGs sometimes did not have enough space to decompress. The only workaround was to duplicate resources and use `targetPlatforms` to specify a `pbi` resource for Aplite and a `png` resource for Basalt and Chalk.

The easiest answer was to keep `png` as an alias for `pbi` on Aplite—but then there's no way of generating a real PNG for Aplite. Furthermore, the `png`, `pbi` and `pbi8` trio was getting confusing, so we decided to do something else.

## "bitmap" to the rescue

As of SDK 3.8, `png`, `pbi` and `pbi8` **are all deprecated**. We are instead introducing a new resource type, `bitmap`. This new resource type unifies all the existing types, allows the SDK to use its best judgement, increases the flexibility available to developers, and takes the guesswork out of advanced image manipulation. It also removes the generally undesirable forced cropping behavior.

The simplest option is to only specify that you want a `bitmap` resource, and by default the SDK will do the most reasonable thing:

```
{"type": "bitmap","name": "IMAGE\_BERRY\_PUNCH","file": "images/berry-punch.png"}
```

This will create an image with the smallest possible in-memory representation, which will depend on the number of colors. On Aplite, where memory is tight, it will optimize for low memory consumption by creating a pbi. On all other platforms, where there is more memory to spare, it will create a png.

This behavior can be overridden using the following attributes:

- `memoryFormat`: This determines the `GBitmapFormat` that the resulting image will have. The default value is `Smallest`, which picks the value that will use the least memory. If you have specific requirements, you can specify: `SmallestPalette`, `1BitPalette`, `2BitPalette`, `4BitPalette`, `1Bit` or `8Bit`. If an image cannot be represented in the requested format, a build error will result. This, for instance, enables palette manipulation with static checking for confidence that you will have an appropriate palette to manipulate.
- `spaceOptimization`: This determines whether we should optimize the image for resource space (`storage`) or memory (`memory`). The default depends on the memory available on the platform: Aplite defaults to `memory`, while other platforms default to `storage`.
- `storageFormat`: This explicitly states whether an image should be stored on flash as a PNG or pbi image. In most cases you should not specify this, and instead depend on `spaceOptimization`. However, if you read resources directly, this option exists to force a value.

So if you want an image that will always have a 2-bit palette and use as little memory as possible, you can do this:

```
{"type": "bitmap","name": "IMAGE\_TIME\_TURNER","file": "images/time-turner.png","memoryFormat": "2BitPalette","spaceOptimization": "memory"}
```

The resulting image will always have `GBitmapFormat2BitPalette`, even if it could have a 1-bit palette. If it has more than four colors, the build will fail.

In SDK 3.8-beta8, this would result in a 2-bit palettized pbi. However, this is not guaranteed: we can change the format in the future, as long as the result has [`GBitmapFormat2BitPalette`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GBitmapFormat2BitPalette "GBitmapFormat2BitPalette") and we prefer to optimise for memory consumption where possible.

Finally, note that some combinations are impossible: for instance, a `1Bit` image can never be stored as a PNG, so `"storageFormat": "png"` combined with `"memoryFormat": "1Bit"` will be a compile error.

## Migration

If you have an existing app, how do you migrate it to use the new `bitmap` type?

If you were depending on the `pbi` cropping behavior, you will have to manually crop your image. Beyond that, this table gives the equivalences:

| SDK 3.7 type | `bitmap` specification |
| --- | --- |
| `png` | `{"type": "bitmap"}` |
| `pbi` | `{"type": "bitmap", "memoryFormat": "1Bit"}` |
| `pbi8` | `{"type": "bitmap", "storageFormat": "pbi"}` |

`png-trans` has been left out of this entire exercise. Its behavior is unchanged: it will produce two pbis with `GBitmapFormat1Bit`. However, `png-trans` is also deprecated and discouraged. As of SDK 3.8, all platforms support transparency in images, and so should use `bitmap` instead.

If you have any questions, you can find us on Discord or [contact us](https://developer.repebble.com/contact.md).

* * *


---


---

# Time to Add Color to These Pebbles

Source: https://developer.repebble.com/blog/2015/02/26/KS-update-for-developers/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 26 February 2015
- [Team Pebble](https://developer.repebble.com/blog/authors/pebble/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/)
- [Comments](https://developer.repebble.com/blog/2015/02/26/KS-update-for-developers.md#comments)

![](https://developer.repebble.com/assets/images/blog/Pebble_Watch_3Up_Small.png)

You [might](https://www.kickstarter.com/blog/six-hours-in-pebble-time) [have](http://techcrunch.com/2015/02/24/pebble-smashes-through-6-5m-on-kickstarter-in-half-a-day/) [noticed](http://www.cnn.com/videos/tech/2015/02/25/ns-pebble-time-smartwatch-ceo.cnn) [on](http://www.cnbc.com/id/102455422) [the](http://www.theverge.com/2015/2/24/8091175/pebble-time-watch-wearable-platform-eric-migicovsky-interview) [Internet](http://www.reddit.com/r/IAmA/comments/2x5aj4/were_eric_migicovsky_the_creators_of_pebble_time/) that we announced the brand new Pebble Time on Tuesday. Almost 50,000 members of our community have already backed the [project on Kickstarter](https://www.kickstarter.com/projects/597507018/pebble-time-awesome-smartwatch-no-compromises) this week.

Most important for all of you is that today we are announcing the first developer preview of Pebble SDK 3.0. This new SDK is available right now to all Pebble developers, via [CloudPebble](https://cloudpebble.repebble.com/) or to [install on your computer](https://developer.repebble.com/sdk/download/). Both versions include an emulator with support for the new hardware, and of course the color screen!

 ![](https://developer.repebble.com/assets/images/blog/fill-up.gif) ![](https://developer.repebble.com/assets/images/blog/test7.png) ![](https://developer.repebble.com/assets/images/blog/isotime.gif) ![](https://developer.repebble.com/assets/images/blog/block-world.gif)

Even better: all current Pebble apps will still work on the new Pebble Time!

Apps built with Pebble SDK 3.0 are compatible with today’s Pebble and will be compatible with Pebble Time. Switching to 3.0 only requires minor changes to your application. Once those changes are done, you can easily add color support for Pebble Time watches. By the way, the resolution has not changed (144x168) and we have increased the memory available to apps on Pebble Time to 64kB which should facilitate the transition.

> **For help porting your app to 3.0, take a look at our Migration Guide.**

We are also sharing with you the documentation for the timeline. As explained in our [Kickstarter video](https://d2pq0u4uni88oo.cloudfront.net/assets/003/333/414/b0eadb909090b2df2b6a5b7a54a900d1_h264_high.mp4), the timeline is a key component of Pebble Time, and it will also be supported by Pebble and Pebble Steel later this year. The timeline is built around a few new PebbleKit JavaScript functions and web APIs that you will call from your own backend. Please note that the API endpoints are not available yet.

> **Read the new [Pebble timeline guide](https://developer.repebble.com/guides/pebble-timeline.md).**

There are a lot of other new features in 3.0 such as:

- Support for 64 colors which all [have a name](https://developer.repebble.com/tools/color-picker/)!
- A brand new [animation framework](https://developer.repebble.com/docs/c/User_Interface/Animation.md "Animation")
- PNG and Animated PNG support in the SDK
- Detecting which platforms you are building for at compile time
- Much more to come!

> **For more details of these and other features, take a look at [What’s New in SDK 3.0](https://developer.repebble.com/sdk/whats-new/).**

Much Love and Happy Pebbling! - Team Pebble

* * *


---


---

# Bezier Curves and GPaths on Pebble

Source: https://developer.repebble.com/blog/2015/02/13/Bezier-Curves-And-GPaths/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 13 February 2015
- [Łukasz Zalewski](https://developer.repebble.com/blog/authors/lukasz/)
- [Beautiful Code](https://developer.repebble.com/blog/tags/beautiful-code/)
- [Comments](https://developer.repebble.com/blog/2015/02/13/Bezier-Curves-And-GPaths.md#comments)

![](https://developer.repebble.com/assets/images/blog/bezier-banner.png)

Drawing complex paths requires a lot of manual work on Pebble. Here I'll show you how to do this efficiently and quickly using a Pebble-optimized [`GPath`](https://developer.repebble.com/docs/c/Graphics/Drawing_Paths.md#GPath "GPath") algorithm and Bezier curves.

## Why Bezier Curves?

Typically, when a developer wants to create curve-based graphics on Pebble he has to use prepared bitmaps or complex GPaths (or generate paths with [svg2gpath](http://gpathsvg.org/)). Both of those approaches have serious downsides: bitmaps require resource space to store, memory to process and rotating bitmaps is a complex operation. Detailed GPaths, while fast in processing, can take a long time to design without special tools.

Bezier curves are a very interesting solution, which may seem computationally excessive but solves the obstacles of both the previous methods. Because they're so simple to use they are common elements in many graphic systems, primarly vector based graphics.

## Drawing Bezier Curves

The mathematical formula for a Bezier curve can be found on [Wikipedia](http://en.wikipedia.org/wiki/Composite_B%C3%A9zier_curve). We can fairly easily turn it into C code, but we have to make a couple of important decisions. The formula itself is linear and requires us to decide how many steps we want to take in order to draw our Bezier curve. It's safe to assume that calculating 1000 points on our Bezier curve should be enough to display a continuous line on the small Pebbles screen.

```
void naive\_bezier(GContext \*ctx, GPoint points[]) {for (double t = 0.0; t\<1.0; t += 0.001) {double tx = pow\_d(1-t, 3) \* points[0].x + 3 \* t \* pow\_d(1-t, 2) \* points[1].x +3 \* pow\_d(t, 2) \* (1-t) \* points[3].x + pow\_d (t, 3) \* points[2].x;double ty = pow\_d(1-t, 3) \* points[0].y + 3 \* t \* pow\_d(1-t, 2) \* points[1].y +3 \* pow\_d(t, 2) \* (1-t) \* points[3].y + pow\_d(t, 3) \* points[2].y;graphics\_draw\_pixel(ctx, GPoint(tx, ty));}}
```

**Notes:**

- `pow_d(double a, int b)` is simply a function which returns `b` to the power of `a`.

- `points` contains array of 4 points used as parameters for drawing the Bezier curve.

While this approach gives us precise results its also very computationally expensive. Most of the work done by the CPU is redundant as most of those points overlap each other due to the low screen resolution.

## Optimizing for Pebble

The simplest optimization would be reducing the number of steps and drawing lines between computed points. While this will significantly reduce calculation time, it will also make the curve less precise and pleasing to the eye. But what if we could dynamically calculate the number of segments needed to create perfectly smooth curve? Here's a method published by Maxim Shermanev which you can find out more about on his website: [www.antigrain.com](http://www.antigrain.com/research/adaptive_bezier/index.html).

Below you can see code from his research adapted to work efficiently on the Pebble architecture:

```
void recursive\_bezier\_fixed(int x1, int y1, int x2, int y2, int x3, int y3, int x4, int y4){// Calculate all the mid-points of the line segmentsint x12= (x1 + x2) / 2;int y12= (y1 + y2) / 2;int x23= (x2 + x3) / 2;int y23= (y2 + y3) / 2;int x34= (x3 + x4) / 2;int y34= (y3 + y4) / 2;int x123= (x12 + x23) / 2;int y123= (y12 + y23) / 2;int x234= (x23 + x34) / 2;int y234= (y23 + y34) / 2;int x1234 = (x123 + x234) / 2;int y1234 = (y123 + y234) / 2;// Angle Conditionint32\_t a23 = atan2\_lookup((y3 - y2) / fixedpoint\_base, (x3 - x2) / fixedpoint\_base);int32\_t da1 = abs(a23 - atan2\_lookup((y2 - y1) / fixedpoint\_base, (x2 - x1) / fixedpoint\_base));int32\_t da2 = abs(atan2\_lookup((y4 - y3) / fixedpoint\_base, (x4 - x3) / fixedpoint\_base) - a23);if(da1 \>= TRIG\_MAX\_ANGLE) da1 = TRIG\_MAX\_ANGLE - da1;if(da2 \>= TRIG\_MAX\_ANGLE) da2 = TRIG\_MAX\_ANGLE - da2;if(da1 + da2 \< m\_angle\_tolerance){// Finally we can stop the recursionadd\_point(x1234 / fixedpoint\_base, y1234 / fixedpoint\_base);return;}// Continue subdivisionrecursive\_bezier\_fixed(x1, y1, x12, y12, x123, y123, x1234, y1234); recursive\_bezier\_fixed(x1234, y1234, x234, y234, x34, y34, x4, y4); }bool bezier\_fixed(GPathBuilder \*builder, GPoint p1, GPoint p2, GPoint p3, GPoint p4) {// Translate points to fixedpoint realmsint32\_t x1 = p1.x \* fixedpoint\_base;int32\_t x2 = p2.x \* fixedpoint\_base;int32\_t x3 = p3.x \* fixedpoint\_base;int32\_t x4 = p4.x \* fixedpoint\_base;int32\_t y1 = p1.y \* fixedpoint\_base;int32\_t y2 = p2.y \* fixedpoint\_base;int32\_t y3 = p3.y \* fixedpoint\_base;int32\_t y4 = p4.y \* fixedpoint\_base;if (recursive\_bezier\_fixed(builder, x1, y1, x2, y2, x3, y3, x4, y4)) {return gpath\_builder\_line\_to\_point(builder, p4);}return false;}
```

**Notes:**

- This code uses fixedpoint integers since the Pebble CPU doesn't support floating point operations. You can find more about that in a talk given by Matthew Hungerford during 2014 Pebble Developer Retreat (video available [here](https://www.youtube.com/watch?v=8tOhdUXcSkw)).

- To determine the angle, the algorithm calculates parameters of the curve at given points. This implementation is very effective since Pebble's `atan2_lookup` is just looking up that value in a precomputed table.

- `m_angle_tolerance` is the angle of the curve we're looking for, expressed in degrees. In our case it's 10 degrees: `int32_t m_angle_tolerance = (TRIG_MAX_ANGLE / 360) * 10;`

## Applying Code to GPath

In order to make it easy for developers, we have prepared the GPathBuilder library which will ease the process of creating GPaths out of a few Bezier curves and/or lines. The resulting path can already be manipulated with the [existing APIs](https://developer.repebble.com/docs/c/Graphics/Drawing_Paths.md). You can find it on the [pebble-hacks Github page](https://github.com/pebble-hacks/gpath-bezier) along with a simple demo app.

Usage is extremely simple. Here are the main functions in the API:

- `GPathBuilder* gpath_builder_create(uint32_t max_points)` will create the GPathBuilder object you will need to use in order to create a GPath with Bezier curves. `max_points` sets the limit on number of points created in the process.
- `void gpath_builder_destroy(GPathBuilder *builder)` will destroy the GPathBuilder object and free the memory it used.
- `bool gpath_builder_line_to_point(GPathBuilder *builder, GPoint to_point)` will create a straight line from last point to the given point.
- `bool gpath_builder_curve_to_point(GPathBuilder *builder, GPoint to_point, GPoint control_point_1, GPoint control_point_2)` will create a Bezier curve from the last point to a given point (`to_point`), `control_point_1` and `control_point_2` are used as parameters for the Bezier curve for last point and given point respectively.
- `GPath* gpath_builder_create_path(GPathBuilder *builder)` will return a GPath object ready to be used in your graphic routine. Remember that the GPathBuilder is not being destroyed in the process and you have to do that manually.

Below is shown a simple shape involving two curves and the code required to create the path:

![result](https://developer.repebble.com/assets/images/blog/bezier-result.png)

```
// Create GPathBuilder objectGPathBuilder \*builder = gpath\_builder\_create(MAX\_POINTS);// Move to the starting point of the GPathgpath\_builder\_move\_to\_point(builder, GPoint(0, -60));// Create curvegpath\_builder\_curve\_to\_point(builder, GPoint(60, 0), GPoint(35, -60), GPoint(60, -35));// Create straight linegpath\_builder\_line\_to\_point(builder, GPoint(-60, 0));// Create another curvegpath\_builder\_curve\_to\_point(builder, GPoint(0, 60), GPoint(-60, 35), GPoint(-35, 60));// Create another straight linegpath\_builder\_line\_to\_point(builder, GPoint(0, -60));// Create GPath object out of our GPathBuilder objects\_path = gpath\_builder\_create\_path(builder);// Destroy GPathBuilder objectgpath\_builder\_destroy(builder);// Get window boundsGRect bounds = layer\_get\_bounds(window\_get\_root\_layer(window));// Move newly created GPath to the center of the screengpath\_move\_to(s\_path, GPoint((int16\_t)(bounds.size.w/2), (int16\_t)(bounds.size.h/2)));
```

And there you have it, complex GPaths built with a few lines of code.

## Conclusion

This library should make it easier to create amazing graphics on Pebble and can be used in animations as it's lightweight and fast. Bear in mind that the GPathBuilder temporarily uses RAM proportinal to `max_points` until `gpath_builder_destroy` is called. You can find the example app and library code on the [pebble-hacks Github page](https://github.com/pebble-hacks/gpath-bezier).

We are also looking forward to this technology being used in online tools such as [SVG to Pebble GPath Converter](http://gpathsvg.org/) by awesome Pebble developer [Rajendra Serber](https://github.com/ardnejar).

* * *


---

