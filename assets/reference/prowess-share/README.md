# Luna handoff — share.jpg (D.L. Dec 31 marketing preview)
Cliff push route is UTF-8 text only; OG crawlers need a real binary file.
1. base64 -d share.jpg.b64 > share.jpg  (1200x630, club marquee + tagline)
2. Commit share.jpg to repo ROOT.
3. In index.html swap og:image + twitter:image to
   https://arkive2025.github.io/Prowess/share.jpg and og:image width/height to 1200/630.
4. Bump markers+CACHE together, verify live + facebookexternalhit UA.
