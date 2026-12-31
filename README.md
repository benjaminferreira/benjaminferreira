<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.svg">
  <img src="assets/header-light.svg" width="100%" alt="Benjamin Ferreira, senior front-end engineer. Accessibility and design systems. Overland Park, KS. Currently: rebuilding 2ndhand.">
</picture>

I build interfaces in React and Next.js, with a focus on accessibility (WCAG 2.2) and design systems. By day I'm a senior software engineer at Netsmart, working on healthcare software.

### Projects

<p>
  <a href="https://github.com/reece-berens/vex-emcee-app"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/card-vex-dark.svg">
    <img src="assets/card-vex-light.svg" width="49%" alt="VEX Emcee project card">
  </picture></a>
  <a href="https://github.com/benjaminferreira/2ndhand"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/card-2ndhand-dark.svg">
    <img src="assets/card-2ndhand-light.svg" width="49%" alt="2ndhand project card">
  </picture></a>
</p>

**[VEX Emcee](https://github.com/reece-berens/vex-emcee-app)** · [live demo](https://vex-emcee.vercel.app)<br>
A phone-first companion app for VEX Robotics tournament emcees, with match lists, scoreboards and team stats. I designed and built the Next.js front end, including its token-based design system and 98 Vitest tests. Reece Berens built the .NET back end.

**[2ndhand](https://github.com/benjaminferreira/2ndhand)** · `in progress`<br>
One place to keep notes on your favorite thrift stores, like their hours, whether there's a changing room, and what each one is good for, so you don't have to look it all up again every time you go. It's being rebuilt from scratch.

*Portfolio in progress!*

### Elsewhere

[LinkedIn](https://www.linkedin.com/in/benjamin-ferreira) · benjamin.j.ferreira@gmail.com

<details>
<summary>About the header</summary>
<br>

The header and the project cards are SVG files, made by a small Python script in `scripts/build_svgs.py`. GitHub won't let a README load outside fonts or run any code, so the font (Shippori Antique B1) is packed into each file, trimmed down to just the 42 characters they use. That keeps the files between 12 and 15 KB. The animation is plain CSS inside the SVG, and it doesn't play if your device is set to reduce motion. Each file has a second copy for dark mode, and GitHub picks one based on your theme. The sticky note reads its text from `currently.txt`.

</details>
