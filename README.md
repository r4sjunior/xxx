# Natal Teletexto

Câmera ao vivo com efeito teletexto glitch (base 1-bit + glifos, caveirinhas e xadrez tremendo) para fotografar os pontos turísticos de Natal-RN.

- `app/` — o app web (PWA): foto 1:1 ou 9:16 e vídeo 9:16 de até 60 s em MP4 (WebCodecs + mp4-muxer).
- `natal_glitch.py` — gerador em Python das imagens estáticas (`python natal_glitch.py [seed]`), saída em `natal/`.
- `01.jpeg` — imagem de referência do estilo.

Deploy na Vercel: site estático servido da pasta `app/` (ver `vercel.json`).
