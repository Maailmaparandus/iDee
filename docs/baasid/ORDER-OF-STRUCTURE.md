# Order of Structure — baasid, nimeruumid, endpointid

Owner direction 2026-12-29: all server/registry bases downloaded into our own
base + Drive, so API addresses can be updated by us and rebroadcast with
extra connections.

## Hierarchy
1. **Domains** — startupideas.ee, linnapea.ee, arvutiministeerium.ee, patt.ee,
   jumalale.ee, kriminaalpolitsei.ee. Domain = root + proof.
2. **Namespaces** — domain reversed: `ee.startupideas`. Belongs to domain owner.
3. **Endpoints** — namespace + app: `ee.startupideas/varavad`.
4. **Registers** — JSON data independent of design; many frontends, one base.
5. **Feeds** — RSS / DCAT-AP / llms.txt / sitemap carry updates outward.

## Update + broadcast flow
Harvester (`harvest_bases.py`) pulls bases -> manifest with sha256/date/source/
licence -> our registers add connections (IP/DNS cards, access cards, history)
-> frontends + MCP/API serve same JSON -> feeds rebroadcast. Version in every
record; old versions kept as aliases.

## Namespace rules (examples)
- `ee.startupideas/varavad` from **startupideas.ee** reversed; proof = DNS TXT
  or `/.well-known/mcp-registry-auth` file on that domain.
- `eu.startupideas/varavad` requires control of **startupideas.eu**. Prefix is
  not a free choice; it is the domain.
- `io.github.maailmaparandus/varavad` from GitHub org; proof = GitHub login.
- Multiple names/aliases allowed: publish separate entries (brand name +
  English descriptive), old name stays as alias.
- Machines review namespace proof, not content quality. Registry checks you
  control domain/GitHub; nobody grades usefulness or truth — our catalogue
  and audit layer is the value on top.
- Names permanent, cannot rename. Choose right once, reserve early.

## Bases (see manifest.json for sizes/counts/licences)
- MCP official registry search exports (full sync: `--full`, 1 req/s,
  then `updated_since` increments; aggregator docs expect downstream copies)
- dataportals-registry catalogs + software (CC-BY-4.0)
- data.europa.eu catalogue list + details
- APIs.guru list.json (definitions CC0)
- Our own registers index
