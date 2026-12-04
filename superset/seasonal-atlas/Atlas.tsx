import { months, observationMatrix } from './model';

interface Props {
  matrix: ReturnType<typeof observationMatrix>;
  displayPercent: boolean;
}

export default function Atlas({ matrix, displayPercent }: Props) {
  const max = Math.max(1, ...matrix.values.flat());
  return (
    <section
      aria-label="Seasonal Observation Atlas"
      style={{ maxWidth: '100%', padding: 12 }}
    >
      <div style={{ overflowX: 'auto' }}>
        {matrix.total === 0 ? (
          <p role="status">No observations match the selected filters.</p>
        ) : (
          <table
            style={{
              width: '100%',
              minWidth: 610,
              borderCollapse: 'separate',
              borderSpacing: 3,
            }}
          >
            <caption style={{ textAlign: 'left' }}>
              {matrix.total.toLocaleString()} recorded observations ·{' '}
              {displayPercent
                ? 'Share within each continent'
                : 'Count by continent and observation month'}
            </caption>
            <thead>
              <tr>
                <th scope="col">Continent</th>
                {months.map(month => (
                  <th scope="col" key={month}>
                    {month}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {matrix.labels.map((label, row) => {
                const denominator = matrix.values[row].reduce(
                  (sum, count) => sum + count,
                  0,
                );
                return (
                  <tr key={label}>
                    <th scope="row" style={{ textAlign: 'left' }}>
                      {label}
                    </th>
                    {matrix.values[row].map((count, index) => {
                      const share = denominator ? count / denominator : 0;
                      const intensity = displayPercent ? share : count / max;
                      const color = intensity > 0.48 ? '#fff' : '#17362a';
                      return (
                        <td
                          aria-label={
                            count === 0 ? 'Zero observations' : undefined
                          }
                          title={`${label}, ${
                            months[index]
                          }: ${count} observations (${(share * 100).toFixed(
                            1,
                          )}% of ${denominator})`}
                          key={months[index]}
                          style={{
                            padding: 5,
                            borderRadius: 3,
                            textAlign: 'right',
                            color,
                            background: count
                              ? `hsl(151 40% ${94 - intensity * 67}%)`
                              : '#f0f0ec',
                          }}
                        >
                          {displayPercent
                            ? `${(share * 100).toFixed(1)}%`
                            : count}
                        </td>
                      );
                    })}
                  </tr>
                );
              })}
            </tbody>
          </table>
        )}
      </div>
      <p style={{ margin: '8px 0 2px' }}>
        Colour scale: 0 to{' '}
        {displayPercent ? '100% within a continent' : `${max} observations`}.
        Unknown denotes missing source geography or month.
      </p>
      <footer>
        BloomAtlas · {matrix.versions.join(', ') || 'No matching snapshot rows'}{' '}
        · Developed by Tuğçe Topuz
      </footer>
    </section>
  );
}
