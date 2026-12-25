# Biohacker Wiki

An open-source, community-driven knowledge base for biohacking, nootropics, supplements, and self-optimization.

## 🌐 Live Wiki

<https://biohackerwiki.com>, running on [Wiki.js](https://js.wiki/), with a [Study Browser](https://biohackerwiki.com/studies/) for the scored study lists. Articles are edited in the wiki, not in this repository.

## 🎯 Mission

Create a comprehensive, evidence-based resource for biohackers that:
- Fills gaps left by limited resources like examine.com
- Covers more than just psychoactives (unlike psychonautwiki)
- Is community-editable with quality controls

## 📚 Documentation

- [Governance](./GOVERNANCE.md): Community rules, contributor tiers, moderation
- [Contributing](./CONTRIBUTING.md): How to add/edit content
- [Article Template](./templates/article-template.md): Standard format for entries

The wiki's own pages are the current rules, and these files are older than them: [How to Contribute](https://biohackerwiki.com/about/how-to-contribute), [Article Template](https://biohackerwiki.com/about/article-template), [Evidence Levels](https://biohackerwiki.com/about/evidence-levels).

## 🚀 Deployment

- **Wiki**: Wiki.js with PostgreSQL
- **Proxy** ([`proxy/`](./proxy)): the public entry point, a Caddy container that forwards to Wiki.js. It also handles redirects, brand icons, `sitemap.xml` and `robots.txt`, serves the [Study Browser](./proxy/studies/README.md), and runs the [correction relay](./proxy/RELAY.md).
- **Hosting**: [Railway](https://railway.app/)

A push to `main` redeploys the proxy. Before pushing, run `scripts/check_all.sh` (see [evals/README.md](./evals/README.md)). AI agents: read [AGENTS.md](./AGENTS.md) first.

## 🤝 Contributing

We welcome contributions! See our [Contributing Guide](./CONTRIBUTING.md) to get started.

## 📄 License

Content is licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
