# BloomAtlas Flower Story (Grafana panel plugin)

Developed by Samira Porduğan for SEN0415 Advanced Web Programming.

Flower Story shows the flower selected in World Explorer: the observation photo and its credit, a reference gallery from Wikimedia Commons, the sourced name origin, regional flowering evidence, habitat and cultural notes, and Bloom Oracle similar-flower suggestions with an explanation for each match. Sections without verified content show "No verified record available."

The panel renders the Grafana query results from the BloomAtlas Data source. Bloom Oracle's method and benchmark are described in [docs/ai-evaluation.md](../../docs/ai-evaluation.md).

## Development

```bash
npm ci
npm run lint
npm run typecheck
npm run test:ci
npm run build
```
