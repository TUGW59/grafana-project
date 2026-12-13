# BloomAtlas World Explorer (Grafana panel plugin)

Developed by Tuğçe Topuz for SEN0415 Advanced Web Programming.

World Explorer shows sourced flower observations on an interactive world map. It offers continent, country, biome, month and species filters, an observation trail, insights, comparison, country coverage, and a historical replay of observations over WebSocket. Selecting an observation opens it in Flower Story.

The panel renders the Grafana query results from the BloomAtlas Data source.

## Development

```bash
npm ci
npm run lint
npm run typecheck
npm run test:ci
npm run build
```
