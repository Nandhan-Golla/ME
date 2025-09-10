'use client'

import { useState, useEffect, useRef } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import {
  GitBranch, Cpu, Database, Network, Zap, Activity, Brain, Target,
  Play, Pause, RotateCw, Download, Share2, Eye, Settings, Filter,
  Layers, Atom, Beaker, Heart, Microscope, FlaskConical, TrendingUp,
  BarChart3, PieChart, LineChart, Gauge, Clock, CheckCircle, AlertTriangle
} from 'lucide-react'

// You would define these interfaces based on the actual IonQ API response
interface IonqJob {
  id: string;
  name: string;
  status: 'pending' | 'ready' | 'running' | 'completed' | 'canceled' | 'deleted' | 'failed';
  qubits: number;
  time_created: string;
}

interface ComputationNode {
  id: string
  type: 'input' | 'process' | 'quantum' | 'ai' | 'output'
  label: string
  status: 'pending' | 'running' | 'completed' | 'error'
  progress: number
  x: number
  y: number
  connections: string[]
  metadata: {
    duration?: number
    accuracy?: number
    confidence?: number
    resources?: string
  }
}

interface EnhancedComputationGraphProps {
  isRunning?: boolean
  onRecompute?: () => void
  runData?: any
}

export default function EnhancedComputationGraph({
  isRunning = false,
  onRecompute,
  runData
}: EnhancedComputationGraphProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null)
  const [selectedNode, setSelectedNode] = useState<string | null>(null)
  const [viewMode, setViewMode] = useState<'flow' | 'hierarchy' | 'circular' | 'force'>('flow')
  const [animationFrame, setAnimationFrame] = useState(0)
  const [showMetrics, setShowMetrics] = useState(true)
  const [autoLayout, setAutoLayout] = useState(true)
  const [zoomLevel, setZoomLevel] = useState(1)
  const [panOffset, setPanOffset] = useState({ x: 0, y: 0 })
  const [ionqJobs, setIonqJobs] = useState<IonqJob[]>([]);
  const [loading, setLoading] = useState<boolean>(true);

  const fallbackNodes: ComputationNode[] = [
    {
      id: 'upload',
      type: 'input',
      label: 'File Upload',
      status: 'completed',
      progress: 100,
      x: 100,
      y: 100,
      connections: ['extract'],
      metadata: { duration: 2.3, confidence: 0.95, resources: 'CPU: 15%' }
    },
    {
      id: 'extract',
      type: 'ai',
      label: 'Gemini Extraction',
      status: 'completed',
      progress: 100,
      x: 300,
      y: 100,
      connections: ['synopsis', 'targets'],
      metadata: { duration: 8.7, confidence: 0.87, resources: 'GPU: 45%' }
    },
    {
      id: 'synopsis',
      type: 'ai',
      label: 'LLM Synopsis',
      status: 'completed',
      progress: 100,
      x: 500,
      y: 50,
      connections: ['qaoa'],
      metadata: { duration: 5.2, confidence: 0.82, resources: 'GPU: 60%' }
    },
    {
      id: 'targets',
      type: 'process',
      label: 'AlphaFold Targets',
      status: 'completed',
      progress: 100,
      x: 500,
      y: 150,
      connections: ['generation'],
      metadata: { duration: 12.1, confidence: 0.91, resources: 'Network: 80MB' }
    },
    {
      id: 'qaoa',
      type: 'quantum',
      label: 'QAOA Feature Selection',
      status: 'running',
      progress: 67,
      x: 700,
      y: 50,
      connections: ['generation'],
      metadata: { duration: 15.8, confidence: 0.94, resources: 'Quantum: IonQ' }
    },
    {
      id: 'generation',
      type: 'ai',
      label: 'Molecule Generation',
      status: 'pending',
      progress: 0,
      x: 700,
      y: 150,
      connections: ['vqe'],
      metadata: { duration: 0, confidence: 0, resources: 'GPU: 0%' }
    },
    {
      id: 'vqe',
      type: 'quantum',
      label: 'VQE Scoring',
      status: 'pending',
      progress: 0,
      x: 900,
      y: 100,
      connections: ['twin'],
      metadata: { duration: 0, confidence: 0, resources: 'Quantum: Pending' }
    },
    {
      id: 'twin',
      type: 'ai',
      label: 'Virtual Twin Simulation',
      status: 'pending',
      progress: 0,
      x: 1100,
      y: 100,
      connections: ['results'],
      metadata: { duration: 0, confidence: 0, resources: 'CPU: 0%' }
    },
    {
      id: 'results',
      type: 'output',
      label: 'Results & Analysis',
      status: 'pending',
      progress: 0,
      x: 1300,
      y: 100,
      connections: [],
      metadata: { duration: 0, confidence: 0, resources: 'Storage: 0MB' }
    }
  ];
  const [nodes, setNodes] = useState<ComputationNode[]>(fallbackNodes);
  
  const [lambdaIterations, setLambdaIterations] = useState<Array<{
    iteration: number
    lambda: number
    energy: number
    gradient: number
    convergence: number
  }>>([])
  
  const [calculationMetrics, setCalculationMetrics] = useState({
    totalIterations: 0,
    currentLambda: 0,
    bestLambda: 0,
    convergenceRate: 0,
    computationTime: 0
  })

  // The endpoint of your local Python proxy server
  const API_ENDPOINT = 'http://localhost:5000/api/ionq-jobs';

  useEffect(() => {
    const fetchIonqJobs = async () => {
      try {
        setLoading(true);
        const response = await fetch(API_ENDPOINT);
        if (!response.ok) {
          throw new Error('Failed to fetch IonQ jobs');
        }
        const data = await response.json();
        setIonqJobs(data.jobs || []);
      } catch (error) {
        console.error("Could not retrieve IonQ jobs:", error);
        setIonqJobs([]);
      } finally {
        setLoading(false);
      }
    };

    fetchIonqJobs();
    const interval = setInterval(fetchIonqJobs, 30000);

    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    const interval = setInterval(() => {
      setAnimationFrame(prev => prev + 1)
      
      setNodes(prev => prev.map(node => {
        if (node.status === 'running' && node.progress < 100) {
          return {
            ...node,
            progress: Math.min(100, node.progress + Math.random() * 5)
          }
        }
        return node
      }))
    }, 500)

    return () => clearInterval(interval)
  }, [])

  const drawComputationGraph = () => {
    const canvas = canvasRef.current
    if (!canvas) return

    const ctx = canvas.getContext('2d')
    if (!ctx) return

    const width = canvas.width
    const height = canvas.height

    const bgGradient = ctx.createLinearGradient(0, 0, width, height)
    bgGradient.addColorStop(0, '#0f172a')
    bgGradient.addColorStop(0.5, '#1e293b')
    bgGradient.addColorStop(1, '#334155')
    ctx.fillStyle = bgGradient
    ctx.fillRect(0, 0, width, height)

    ctx.save()
    ctx.scale(zoomLevel, zoomLevel)
    ctx.translate(panOffset.x, panOffset.y)

    ctx.strokeStyle = 'rgba(148, 163, 184, 0.5)'
    ctx.lineWidth = 2
    nodes.forEach(node => {
      node.connections.forEach(targetId => {
        const target = nodes.find(n => n.id === targetId)
        if (target) {
          const flowOffset = (animationFrame * 2) % 40
          
          ctx.setLineDash([10, 10])
          ctx.lineDashOffset = flowOffset
          
          if (node.status === 'completed' && target.status !== 'pending') {
            ctx.strokeStyle = 'rgba(34, 197, 94, 0.8)'
          } else if (node.status === 'running') {
            ctx.strokeStyle = 'rgba(59, 130, 246, 0.8)'
          } else {
            ctx.strokeStyle = 'rgba(148, 163, 184, 0.3)'
          }
          
          ctx.beginPath()
          ctx.moveTo(node.x + 50, node.y + 25)
          ctx.lineTo(target.x, target.y + 25)
          ctx.stroke()
          
          const angle = Math.atan2(target.y - node.y, target.x - node.x)
          const arrowX = target.x - 15
          const arrowY = target.y + 25
          
          ctx.save()
          ctx.translate(arrowX, arrowY)
          ctx.rotate(angle)
          ctx.beginPath()
          ctx.moveTo(0, 0)
          ctx.lineTo(-10, -5)
          ctx.lineTo(-10, 5)
          ctx.closePath()
          ctx.fill()
          ctx.restore()
        }
      })
    })

    ctx.setLineDash([])

    nodes.forEach(node => {
      const isSelected = selectedNode === node.id
      const nodeSize = isSelected ? 60 : 50
      
      ctx.fillStyle = 'rgba(0, 0, 0, 0.3)'
      ctx.fillRect(node.x + 3, node.y + 3, 100, nodeSize)
      
      let nodeColor = '#374151'
      switch (node.type) {
        case 'input': nodeColor = '#059669'; break
        case 'process': nodeColor = '#0ea5e9'; break
        case 'quantum': nodeColor = '#8b5cf6'; break
        case 'ai': nodeColor = '#f59e0b'; break
        case 'output': nodeColor = '#ef4444'; break
      }
      
      if (node.status === 'running') {
        const pulse = Math.sin(animationFrame * 0.2) * 0.3 + 0.7
        ctx.fillStyle = `${nodeColor}${Math.floor(pulse * 255).toString(16).padStart(2, '0')}`
      } else {
        ctx.fillStyle = nodeColor
      }
      
      ctx.fillRect(node.x, node.y, 100, nodeSize)
      
      ctx.strokeStyle = isSelected ? '#ffffff' : 'rgba(255, 255, 255, 0.3)'
      ctx.lineWidth = isSelected ? 3 : 1
      ctx.strokeRect(node.x, node.y, 100, nodeSize)
      
      if (node.progress > 0) {
        ctx.fillStyle = 'rgba(0, 0, 0, 0.3)'
        ctx.fillRect(node.x + 5, node.y + nodeSize - 8, 90, 3)
        
        ctx.fillStyle = node.status === 'completed' ? '#10b981' : 
                       node.status === 'running' ? '#3b82f6' : 
                       node.status === 'error' ? '#ef4444' : '#6b7280'
        ctx.fillRect(node.x + 5, node.y + nodeSize - 8, (90 * node.progress) / 100, 3)
      }
      
      const iconY = node.y + 15
      ctx.fillStyle = 'white'
      ctx.font = '16px Arial'
      ctx.textAlign = 'center'
      
      let icon = '●'
      switch (node.type) {
        case 'input': icon = '📁'; break
        case 'process': icon = '⚙️'; break
        case 'quantum': icon = '⚛️'; break
        case 'ai': icon = '🧠'; break
        case 'output': icon = '📊'; break
      }
      
      ctx.fillText(icon, node.x + 20, iconY)
      
      ctx.fillStyle = 'white'
      ctx.font = 'bold 10px Arial'
      ctx.textAlign = 'left'
      ctx.fillText(node.label, node.x + 35, iconY - 5)
      
      ctx.font = '8px Arial'
      ctx.fillStyle = node.status === 'completed' ? '#10b981' : 
                     node.status === 'running' ? '#3b82f6' : 
                     node.status === 'error' ? '#ef4444' : '#6b7280'
      ctx.fillText(node.status.toUpperCase(), node.x + 35, iconY + 8)
      
      if (showMetrics && node.metadata.duration !== undefined) {
        ctx.fillStyle = 'rgba(255, 255, 255, 0.7)'
        ctx.font = '7px Arial'
        ctx.fillText(`${node.metadata.duration.toFixed(1)}s`, node.x + 5, node.y + nodeSize - 12)
        
        if (node.metadata.confidence) {
          ctx.fillText(`${(node.metadata.confidence * 100).toFixed(0)}%`, node.x + 70, node.y + nodeSize - 12)
        }
      }
    })

    ctx.restore()
  }

  useEffect(() => {
    drawComputationGraph()
  }, [nodes, selectedNode, animationFrame, zoomLevel, panOffset, showMetrics])

  const handleCanvasClick = (e: React.MouseEvent) => {
    const rect = e.currentTarget.getBoundingClientRect()
    const x = (e.clientX - rect.left) / zoomLevel - panOffset.x
    const y = (e.clientY - rect.top) / zoomLevel - panOffset.y
    
    const clickedNode = nodes.find(node => 
      x >= node.x && x <= node.x + 100 &&
      y >= node.y && y <= node.y + 50
    )
    
    setSelectedNode(clickedNode ? clickedNode.id : null)
  }

  const selectedNodeData = nodes.find(n => n.id === selectedNode)

  const completedJobs = ionqJobs.filter(job => job.status === 'completed').length;
  const runningJobs = ionqJobs.filter(job => job.status === 'running' || job.status === 'ready').length;
  const pendingJobs = ionqJobs.filter(job => job.status === 'pending').length;
  const totalJobs = ionqJobs.length;

  return (
    <div className="bg-gradient-to-br from-gray-950 via-black to-gray-900 rounded-2xl p-6 border-2 border-gray-800/50">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h2 className="text-2xl font-bold text-white flex items-center gap-2">
            <Atom className="text-purple-400" size={24} />
            IonQ Job Monitor
          </h2>
          <p className="text-gray-300 text-sm">
            Real-time job monitoring with live data
          </p>
        </div>
        
        <div className="flex items-center space-x-2">
          <button
            onClick={() => setShowMetrics(!showMetrics)}
            className={`px-3 py-1 rounded-lg text-xs font-bold transition-all ${
              showMetrics ? 'bg-blue-500 text-white' : 'bg-gray-600 text-gray-300'
            }`}
          >
            Metrics
          </button>
          
          <select
            value={viewMode}
            onChange={(e) => setViewMode(e.target.value as any)}
            className="bg-gray-800 text-white px-3 py-1 rounded-lg text-sm border border-gray-600"
          >
            <option value="flow">Flow Layout</option>
            <option value="hierarchy">Hierarchy</option>
            <option value="circular">Circular</option>
            <option value="force">Force-Directed</option>
          </select>
          
          <button
            onClick={onRecompute}
            className="bg-gradient-to-r from-purple-500 to-indigo-500 hover:from-purple-600 hover:to-indigo-600 text-white px-4 py-2 rounded-lg transition-all flex items-center gap-2"
          >
            <RotateCw size={16} />
            Recompute
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        <div className="lg:col-span-3">
          <div className="bg-black/50 rounded-xl border border-gray-600 overflow-hidden p-6 h-full">
            <h3 className="text-lg font-bold text-white mb-4">Live IonQ Jobs</h3>
            {loading ? (
              <div className="text-center text-gray-400">Loading jobs...</div>
            ) : (
              <div className="space-y-4 max-h-96 overflow-y-auto pr-2">
                {ionqJobs.length > 0 ? (
                  ionqJobs.map(job => (
                    <div key={job.id} className="bg-gray-900/50 p-4 rounded-lg flex items-center justify-between border-l-4"
                      style={{
                        borderColor: job.status === 'completed' ? '#10b981' :
                                     job.status === 'running' || job.status === 'ready' ? '#3b82f6' :
                                     job.status === 'failed' || job.status === 'canceled' ? '#ef4444' : '#6b7280'
                      }}
                    >
                      <div>
                        <div className="text-white text-sm font-bold">{job.name || 'Untitled Job'}</div>
                        <div className="text-gray-400 text-xs">ID: {job.id}</div>
                      </div>
                      <div className="text-right">
                        <div className="text-white text-sm capitalize">{job.status}</div>
                        {job.qubits && <div className="text-gray-500 text-xs">{job.qubits} Qubits</div>}
                      </div>
                    </div>
                  ))
                ) : (
                  <div className="text-center text-gray-500">No jobs found. Please ensure your backend is running and connected to IonQ.</div>
                )}
              </div>
            )}
          </div>
        </div>

        <div className="space-y-4">
          <div className="bg-black/50 rounded-xl p-4 border border-gray-600">
            <h3 className="text-lg font-bold text-white mb-4 flex items-center gap-2">
              <BarChart3 className="text-blue-400" size={18} />
              Quantum Job Statistics
            </h3>
            
            <div className="space-y-3">
              <div className="flex justify-between">
                <span className="text-gray-400 text-sm">Total Jobs:</span>
                <span className="text-white font-bold">{totalJobs}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-400 text-sm">Completed:</span>
                <span className="text-green-400 font-bold">
                  {completedJobs}
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-400 text-sm">Running:</span>
                <span className="text-blue-400 font-bold">
                  {runningJobs}
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-400 text-sm">Pending:</span>
                <span className="text-gray-400 font-bold">
                  {pendingJobs}
                </span>
              </div>
              
              <div className="pt-2 border-t border-gray-600">
                <div className="text-gray-400 text-sm mb-1">Overall Progress</div>
                <div className="w-full bg-gray-700 rounded-full h-2">
                  <div
                    className="h-2 rounded-full bg-gradient-to-r from-blue-500 to-green-500"
                    style={{ 
                      width: `${totalJobs > 0 ? (completedJobs / totalJobs) * 100 : 0}%` 
                    }}
                  />
                </div>
                <div className="text-white text-sm mt-1">
                  {totalJobs > 0 ? ((completedJobs / totalJobs) * 100).toFixed(0) : 0}%
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}