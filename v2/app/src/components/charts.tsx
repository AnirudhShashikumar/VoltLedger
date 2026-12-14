'use client';

import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';

export function Trend({
  data,
  usage,
  collectionLabel = 'Collected against period bills (₹)',
}: {
  data: { period: string; billed: number; paid: number; kWh: number }[];
  usage?: boolean;
  collectionLabel?: string;
}) {
  return (
    <div className="chart" aria-hidden="true">
      <ResponsiveContainer
        width="100%"
        height="100%"
        minWidth={0}
        minHeight={220}
      >
        <BarChart
          accessibilityLayer={false}
          data={data}
          margin={{ top: 12, right: 12, bottom: 8, left: 0 }}
        >
          <CartesianGrid stroke="var(--chart-grid)" vertical={false} />
          <XAxis
            dataKey="period"
            fontSize={12}
            tick={{ fill: 'var(--muted-foreground)' }}
            tickLine={false}
          />
          <YAxis
            fontSize={12}
            tick={{ fill: 'var(--muted-foreground)' }}
            tickLine={false}
            width={53}
          />
          <Tooltip itemStyle={{ color: 'var(--foreground)' }} />
          <Legend
            formatter={(label) => (
              <span style={{ color: 'var(--muted-foreground)' }}>{label}</span>
            )}
          />
          {usage ? (
            <Bar
              name="Consumption (kWh)"
              dataKey="kWh"
              fill="var(--chart-a)"
              radius={[4, 4, 0, 0]}
              isAnimationActive={false}
            />
          ) : (
            <>
              <Bar
                name="Billed (₹)"
                dataKey="billed"
                fill="var(--chart-a)"
                radius={[4, 4, 0, 0]}
                isAnimationActive={false}
              />
              <Bar
                name={collectionLabel}
                dataKey="paid"
                fill="var(--chart-b)"
                radius={[4, 4, 0, 0]}
                isAnimationActive={false}
              />
            </>
          )}
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
