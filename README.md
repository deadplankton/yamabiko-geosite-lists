# yamabiko geosite lists

Selected [v2fly/domain-list-community](https://github.com/v2fly/domain-list-community)
geosite categories converted into text lists that yamabiko can read through
`route.rules` list entries.

GitHub Actions regenerates the lists daily at 12:20 UTC from v2fly's
`dlc.dat_plain.yml`, in which `include:` and affiliation relationships have
already been resolved.

## Lists

- `lists/google-deepmind.txt` — `geosite:google-deepmind`
- `lists/geolocation-cn.txt` — `geosite:geolocation-cn`
- `lists/geolocation-_not_cn.txt` — `geosite:geolocation-!cn`

## yamabiko example

```toml
[route]
domestic = "cn"
refresh = "12h"

rules = [
  "list,https://raw.githubusercontent.com/deadplankton/yamabiko-geosite-lists/main/lists/google-deepmind.txt,proxy",
  "list,https://raw.githubusercontent.com/deadplankton/yamabiko-geosite-lists/main/lists/geolocation-cn.txt,direct",
  "list,https://raw.githubusercontent.com/deadplankton/yamabiko-geosite-lists/main/lists/geolocation-_not_cn.txt,proxy",
]
```

## Conversion notes

- `domain:example.com` becomes `DOMAIN-SUFFIX,example.com`.
- `full:www.example.com` becomes `DOMAIN,www.example.com`. Yamabiko treats
  `DOMAIN` entries in a list as suffix matches, so exact-host semantics are
  widened to include subdomains.
- `keyword:example` becomes `DOMAIN-KEYWORD,example`.
- `regexp:` rules have no yamabiko equivalent and are omitted.

Run the converter manually with:

```bash
python3 convert_geosite.py google-deepmind geolocation-cn 'geolocation-!cn' --out-dir lists
```
