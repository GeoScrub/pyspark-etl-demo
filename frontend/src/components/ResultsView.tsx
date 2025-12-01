interface CityStats {
  city: string
  total_records: number
  avg_age: number
  avg_amount: number
}

interface AgeGroupStats {
  age_group: string
  total_records: number
  avg_amount: number
}

interface Results {
  total_records: number
  city_stats: CityStats[]
  age_group_stats: AgeGroupStats[]
}

interface ResultsViewProps {
  results: Results
  onClose: () => void
}

export default function ResultsView({ results, onClose }: ResultsViewProps) {
  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
      <div className="bg-white rounded-lg shadow-xl max-w-4xl w-full max-h-[90vh] overflow-auto">
        <div className="p-6">
          <div className="flex justify-between items-center mb-6">
            <h2 className="text-2xl font-bold text-gray-800">ETL Results</h2>
            <button
              onClick={onClose}
              className="text-gray-500 hover:text-gray-700 text-2xl font-bold"
            >
              ×
            </button>
          </div>

          <div className="mb-6 p-4 bg-blue-50 rounded-lg">
            <p className="text-lg font-semibold text-gray-700">
              Total Records Processed: <span className="text-blue-600">{results.total_records.toLocaleString()}</span>
            </p>
          </div>

          <div className="mb-6">
            <h3 className="text-xl font-bold text-gray-800 mb-3">City Statistics</h3>
            <div className="overflow-x-auto">
              <table className="min-w-full bg-white border border-gray-300">
                <thead className="bg-gray-100">
                  <tr>
                    <th className="px-4 py-2 border-b text-left text-gray-700">City</th>
                    <th className="px-4 py-2 border-b text-right text-gray-700">Records</th>
                    <th className="px-4 py-2 border-b text-right text-gray-700">Avg Age</th>
                    <th className="px-4 py-2 border-b text-right text-gray-700">Avg Amount</th>
                  </tr>
                </thead>
                <tbody>
                  {results.city_stats.map((stat, idx) => (
                    <tr key={idx} className={idx % 2 === 0 ? 'bg-white' : 'bg-gray-50'}>
                      <td className="px-4 py-2 border-b text-gray-800">{stat.city}</td>
                      <td className="px-4 py-2 border-b text-right text-gray-800">{stat.total_records.toLocaleString()}</td>
                      <td className="px-4 py-2 border-b text-right text-gray-800">{stat.avg_age.toFixed(1)}</td>
                      <td className="px-4 py-2 border-b text-right text-gray-800">${stat.avg_amount.toFixed(2)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          <div>
            <h3 className="text-xl font-bold text-gray-800 mb-3">Age Group Statistics</h3>
            <div className="overflow-x-auto">
              <table className="min-w-full bg-white border border-gray-300">
                <thead className="bg-gray-100">
                  <tr>
                    <th className="px-4 py-2 border-b text-left text-gray-700">Age Group</th>
                    <th className="px-4 py-2 border-b text-right text-gray-700">Records</th>
                    <th className="px-4 py-2 border-b text-right text-gray-700">Avg Amount</th>
                  </tr>
                </thead>
                <tbody>
                  {results.age_group_stats.map((stat, idx) => (
                    <tr key={idx} className={idx % 2 === 0 ? 'bg-white' : 'bg-gray-50'}>
                      <td className="px-4 py-2 border-b text-gray-800">{stat.age_group}</td>
                      <td className="px-4 py-2 border-b text-right text-gray-800">{stat.total_records.toLocaleString()}</td>
                      <td className="px-4 py-2 border-b text-right text-gray-800">${stat.avg_amount.toFixed(2)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          <div className="mt-6 flex justify-end">
            <button
              onClick={onClose}
              className="px-6 py-2 bg-gray-600 text-white rounded-lg hover:bg-gray-700 transition-colors"
            >
              Close
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}
