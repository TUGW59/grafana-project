import { ChartMetadata, ChartPlugin } from '@superset-ui/core';
import buildQuery from './query';
import { observationMatrix, Row } from './model';

export default class BloomAtlasSeasonalChart extends ChartPlugin {
  constructor() {
    super({
      metadata: new ChartMetadata({
        name: 'BloomAtlas Seasonal Observation Atlas — Tuğçe Topuz',
        description:
          'Recorded observations by continent and observation month.',
        thumbnail:
          'data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 width=%22150%22 height=%2280%22%3E%3Crect width=%22150%22 height=%2280%22 fill=%22%23dceadc%22/%3E%3Cpath d=%22M22 19h31v17H22zm37 0h31v17H59zm37 22h31v17H96z%22 fill=%22%2331654c%22/%3E%3C/svg%3E',
        category: 'Distribution',
      }),
      buildQuery,
      controlPanel: {
        controlPanelSections: [
          {
            label: 'Filters',
            expanded: true,
            controlSetRows: [['adhoc_filters']],
          },
          {
            label: 'Display',
            expanded: true,
            controlSetRows: [
              [
                {
                  name: 'display_percent',
                  config: {
                    type: 'CheckboxControl',
                    label: 'Share within continent',
                    default: false,
                    renderTrigger: true,
                  },
                },
              ],
            ],
          },
        ],
      },
      transformProps: ({ queriesData, formData }) => ({
        matrix: observationMatrix((queriesData[0]?.data ?? []) as Row[]),
        displayPercent: formData.displayPercent === true,
      }),
      loadChart: () => import('./Atlas'),
    });
  }
}
