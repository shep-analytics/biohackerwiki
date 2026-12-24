# Biohacker Wiki

An open-source, community-driven knowledge base for biohacking, nootropics, supplements, and self-optimization.

## 🌐 Live Wiki

https://biohackerwiki.com, with a [Study Browser](https://biohackerwiki.com/studies/) for the scored study lists.

## 🎯 Mission

Create a comprehensive, evidence-based resource for biohackers that:
- Fills gaps left by limited resources like examine.com
- Covers more than just psychoactives (unlike psychonautwiki)
- Is community-editable with quality controls

## 📚 Documentation

- [Governance](./GOVERNANCE.md): Community rules, contributor tiers, moderation
- [Contributing](./CONTRIBUTING.md): How to add/edit content
- [Article Template](./templates/article-template.md): Standard format for entries

## 🚀 Deployment

The site runs on [Railway](https://railway.app/):
- **Wiki**: [Wiki.js](https://js.wiki/) with PostgreSQL. Articles live there, not in this repo.
- **Proxy**: [`proxy/`](./proxy/), a Caddy container in front of the wiki. It serves the Study Browser, sitemap, robots.txt and icons, handles redirects, and runs the [correction relay](./proxy/RELAY.md).

A push to `main` redeploys the proxy. Before pushing, run `scripts/check_all.sh` (see [evals/README.md](./evals/README.md)). AI agents: read [AGENTS.md](./AGENTS.md) first.

## 🤝 Contributing

We welcome contributions! See our [Contributing Guide](./CONTRIBUTING.md) to get started.

## 📄 License

Content is licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
