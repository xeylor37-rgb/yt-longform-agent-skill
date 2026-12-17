# Colour guide

The palette families come from the approved sheet's *Costume & Color Guide*. The swatch hex values were measured from the sheet image. The character hexes in `rig/cast.js` were matched to each figure on the sheet.

| family | colours | sheet swatches | characters |
| --- | --- | --- | --- |
| Scholar / Sage | white, ochre, brown | `#FBB311` `#CD6B03` | Narrator (saffron `#FB6B11`), Vātsyāyana (white `#F3EEE2`), Pandit (ochre `#C8822E`) |
| Royal / Elite | maroon, purple, gold | `#AF590D` `#751027` | King (maroon `#590211`, purple `#4B2A63`, gold `#D6971B`) |
| Female — Queen | red, gold, cream | `#B55805` `#DD1D07` | Queen (red `#C00E1F`), Sakhi (saffron `#E97E24`), Patni (orange-red `#F75D17`) |
| Courtesan / Arts | purple, blue, crimson | `#831D3C` `#8A346C` | Courtesan (purple `#5E2A6E`, blue `#2E4A8C`, crimson `#A3122A`) |
| Householder | green, beige, saffron | `#664B17` `#748E51` | Householder, Student, Vaidya, Sakha, Pati |
| General / Guard | blue, red, iron | `#A50C0E` `#24405E` | Jyotishi (navy `#2B3F66`); guards if needed (iron `#6E737A`) |

## Shared constants

| use | value |
| --- | --- |
| skin | `#F8E4CD`, the same stylised cream for everyone |
| ink outline, hair-dark, limbs | `#1B1512` |
| hair | `#16100C` |
| gold jewellery and trim | `#D6971B` |
| bindi and tilak red | `#C8161D` |

## In 3D scenes

- Character colours are multiplied by the scene's `env.tint`, and fog applies, so they sit in the grade.
- Do not counter-grade characters to make them "pop". Separate them with light and depth instead: a rim from the key light, a darker background, or depth of field.
- Keep character saturation at or below the most saturated prop in the set.
