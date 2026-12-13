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
}: {
  data: { period: string; billed: number; paid: number; kWh: number }[];
  usage?: boolean;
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
          data={data}
          margin={{ top: 12, right: 12, bottom: 8, left: 0 }}
        >
          <CartesianGrid stroke="#dae3ec" vertical={false} />
          <XAxis dataKey="period" fontSize={12} tickLine={false} />
          <YAxis fontSize={12} tickLine={false} width={53} />
          <Tooltip />
          <Legend />
          {usage ? (
            <Bar
              name="Consumption (kWh)"
              dataKey="kWh"
              fill="#244ab5"
              radius={[4, 4, 0, 0]}
              isAnimationActive={false}
            />
          ) : (
            <>
              <Bar
                name="Billed (₹)"
                dataKey="billed"
                fill="#244ab5"
                radius={[4, 4, 0, 0]}
                isAnimationActive={false}
              />
              <Bar
                name="Collected against period bills (₹)"
                dataKey="paid"
                fill="#018378"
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
