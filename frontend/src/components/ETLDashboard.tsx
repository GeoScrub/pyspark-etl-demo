import { useState, useEffect, useRef } from 'react'
import ProgressBar from './ProgressBar'
import ResultsView from './ResultsView'

const API_BASE = 'http://localhost:8000'

interface JobState {
  job_id: string
  status: 'pending' | 'running' | 'completed' | 'failed'
  progress: number
  current_step: string
  logs: string[]
  error?: string
  results?: any
}

export default function ETLDashboard() {
  const [jobState, setJobState] = useState<JobState | null>(null)
  const [showResults, setShowResults] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const logEndRef = useRef<HTMLDivElement>(null)
  const pollingIntervalRef = useRef<number | null>(null)

  const scrollToBottom = () => {
    logEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [jobState?.logs])

  const startETLJob = async () => {
    try {
      setError(null)
      const response = await fetch(`${API_BASE}/api/etl/start`, {
        method: 'POST',
      })

      if (!response.ok) {
        throw new Error('Failed to start ETL job')
      }

      const data = await response.json()
      pollJobStatus(data.job_id)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
    }
  }

  const pollJobStatus = (jobId: string) => {
    if (pollingIntervalRef.current) {
      clearInterval(pollingIntervalRef.current)
    }

    const poll = async () => {
      try {
        const response = await fetch(`${API_BASE}/api/etl/status/${jobId}`)

        if (!response.ok) {
          throw new Error('Failed to fetch job status')
        }

        const data: JobState = await response.json()
        setJobState(data)

        if (data.status === 'completed' || data.status === 'failed') {
          if (pollingIntervalRef.current) {
            clearInterval(pollingIntervalRef.current)
            pollingIntervalRef.current = null
          }
        }
      } catch (err) {
        setError(err instanceof Error ? err.message : 'An error occurred')
        if (pollingIntervalRef.current) {
          clearInterval(pollingIntervalRef.current)
          pollingIntervalRef.current = null
        }
      }
    }

    poll()
    pollingIntervalRef.current = window.setInterval(poll, 2000)
  }

  useEffect(() => {
    return () => {
      if (pollingIntervalRef.current) {
        clearInterval(pollingIntervalRef.current)
      }
    }
  }, [])

  const resetDashboard = () => {
    setJobState(null)
    setShowResults(false)
    setError(null)
  }

  const canStartNewJob = !jobState || jobState.status === 'completed' || jobState.status === 'failed'

  return (
    <div className="container mx-auto px-4 py-8 max-w-4xl">
      <div className="bg-white rounded-lg shadow-lg p-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-800 mb-2">PySpark ETL Pipeline Demo</h1>
          <p className="text-gray-600">Real-time progress tracking for data processing</p>
        </div>

        {error && (
          <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg">
            <p className="text-red-700 font-medium">Error: {error}</p>
          </div>
        )}

        <div className="mb-6 flex gap-4">
          <button
            onClick={startETLJob}
            disabled={!canStartNewJob}
            className={`px-6 py-3 rounded-lg font-medium transition-colors ${
              canStartNewJob
                ? 'bg-blue-600 text-white hover:bg-blue-700'
                : 'bg-gray-300 text-gray-500 cursor-not-allowed'
            }`}
          >
            Start ETL Job
          </button>

          {jobState && (
            <>
              {jobState.status === 'completed' && jobState.results && (
                <button
                  onClick={() => setShowResults(true)}
                  className="px-6 py-3 bg-green-600 text-white rounded-lg font-medium hover:bg-green-700 transition-colors"
                >
                  View Results
                </button>
              )}

              {(jobState.status === 'completed' || jobState.status === 'failed') && (
                <button
                  onClick={resetDashboard}
                  className="px-6 py-3 bg-gray-600 text-white rounded-lg font-medium hover:bg-gray-700 transition-colors"
                >
                  Reset
                </button>
              )}
            </>
          )}
        </div>

        {jobState && (
          <>
            <div className="mb-6">
              <div className="mb-2 flex justify-between items-center">
                <span className="text-sm font-medium text-gray-700">Progress</span>
                <span className="text-sm font-medium text-gray-700">
                  Status:
                  <span className={`ml-2 ${
                    jobState.status === 'running' ? 'text-blue-600' :
                    jobState.status === 'completed' ? 'text-green-600' :
                    jobState.status === 'failed' ? 'text-red-600' :
                    'text-gray-600'
                  }`}>
                    {jobState.status.toUpperCase()}
                  </span>
                </span>
              </div>
              <ProgressBar progress={jobState.progress} />
            </div>

            <div className="mb-6 p-4 bg-gray-50 rounded-lg">
              <p className="text-gray-700 font-medium">
                Current Step: <span className="text-blue-600">{jobState.current_step}</span>
              </p>
              {jobState.error && (
                <p className="mt-2 text-red-600 font-medium">
                  Error: {jobState.error}
                </p>
              )}
            </div>

            <div className="mb-4">
              <h3 className="text-lg font-semibold text-gray-800 mb-2">Log Output</h3>
              <div className="bg-gray-900 text-gray-100 p-4 rounded-lg h-64 overflow-y-auto font-mono text-sm">
                {jobState.logs.length === 0 ? (
                  <p className="text-gray-500">No logs yet...</p>
                ) : (
                  <>
                    {jobState.logs.map((log, idx) => (
                      <div key={idx} className="mb-1">
                        {log}
                      </div>
                    ))}
                    <div ref={logEndRef} />
                  </>
                )}
              </div>
            </div>
          </>
        )}

        {!jobState && (
          <div className="text-center py-12">
            <p className="text-gray-500 text-lg">Click "Start ETL Job" to begin processing</p>
            <p className="text-gray-400 mt-2">
              The job will generate 10,000 sample records, clean and transform the data, then export to Parquet format
            </p>
          </div>
        )}
      </div>

      {showResults && jobState?.results && (
        <ResultsView results={jobState.results} onClose={() => setShowResults(false)} />
      )}
    </div>
  )
}
