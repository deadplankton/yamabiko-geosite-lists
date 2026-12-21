# yamabiko geosite lists

All [v2fly/domain-list-community](https://github.com/v2fly/domain-list-community)
geosite categories converted into text lists that yamabiko can read through
`route.rules` list entries.

GitHub Actions regenerates every list daily at 12:20 UTC from v2fly's
`dlc.dat_plain.yml`, in which `include:` and affiliation relationships have
already been resolved. Categories removed upstream are removed here too.

## Finding a list

Each category becomes one file under `lists/`, named after the category:

- `geosite:google-deepmind` → `lists/google-deepmind.txt`
- `geosite:geolocation-cn` → `lists/geolocation-cn.txt`
- `geosite:geolocation-!cn` → `lists/geolocation-_not_cn.txt`
  (`!` is written as `_not_` in file names)

Reference only the categories you need in `yamabiko.toml`; there is no reason
to load all of them.

## yamabiko example

```toml
[route]
domestic = "cn"
refresh = "12h"

rules = ["list,https://raw.githubusercontent.com/deadplankton/yamabiko-geosite-lists/main/lists/google-deepmind.txt,proxy", "list,https://raw.githubusercontent.com/deadplankton/yamabiko-geosite-lists/main/lists/geolocation-cn.txt,direct", "list,https://raw.githubusercontent.com/deadplankton/yamabiko-geosite-lists/main/lists/geolocation-_not_cn.txt,proxy"]
```

Note that yamabiko's simplified configuration parser reads one key-value pair
per line, so the whole `rules` array must stay on a single line.

## Conversion notes

- `domain:example.com` becomes `DOMAIN-SUFFIX,example.com`.
- `full:www.example.com` becomes `DOMAIN,www.example.com`. Yamabiko treats
  `DOMAIN` entries in a list as suffix matches, so exact-host semantics are
  widened to include subdomains.
- `keyword:example` becomes `DOMAIN-KEYWORD,example`.
- `regexp:` rules have no yamabiko equivalent and are omitted.

Regenerate everything manually with:

```bash
python3 convert_geosite.py --all --out-dir lists
```

Or convert selected categories, including attribute-filtered variants:

```bash
python3 convert_geosite.py google-deepmind geolocation-cn 'geolocation-!cn' google@ads --out-dir lists
```
