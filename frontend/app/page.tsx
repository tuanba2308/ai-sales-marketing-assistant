'use client'

import { useState } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Textarea } from '@/components/ui/textarea'
import { Label } from '@/components/ui/label'
import { Badge } from '@/components/ui/badge'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Brain, Rocket, BarChart3, Settings, Loader2 } from 'lucide-react'
import { ProductInputForm } from '@/components/product-input-form'
import { AgentStatusCard } from '@/components/agent-status-card'
import { StrategyDisplay } from '@/components/strategy-display'
import { ActivityTimeline } from '@/components/activity-timeline'
import { PerformanceCharts } from '@/components/performance-charts'
import { AdminPanel } from '@/components/admin-panel'
import { useAgent } from '@/hooks/use-agent'
import { useWebSocket } from '@/hooks/use-websocket'

export default function HomePage() {
  const [activeTab, setActiveTab] = useState('generate')
  const { agentStatus, isLoading: agentLoading } = useAgent()
  const { isConnected, connectionStatus } = useWebSocket()

  return (
    <div className="min-h-screen bg-gradient-to-br from-background via-background to-muted/20">
      {/* Header */}
      <header className="border-b bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
        <div className="container mx-auto px-4 py-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary text-primary-foreground">
                <Brain className="h-6 w-6" />
              </div>
              <div>
                <h1 className="text-2xl font-bold gradient-text">
                  AI Sales & Marketing Assistant
                </h1>
                <p className="text-sm text-muted-foreground">
                  Transform products into profitable marketing strategies
                </p>
              </div>
            </div>
            
            <div className="flex items-center space-x-4">
              <Badge 
                variant={isConnected ? "default" : "destructive"}
                className="text-xs"
              >
                {isConnected ? "Connected" : "Disconnected"}
              </Badge>
              
              {agentStatus && (
                <Badge 
                  variant={
                    agentStatus.status === 'idle' ? 'secondary' :
                    agentStatus.status === 'processing' ? 'default' :
                    'destructive'
                  }
                  className="text-xs"
                >
                  Agent: {agentStatus.status}
                </Badge>
              )}
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="container mx-auto px-4 py-8">
        <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
          <TabsList className="grid w-full grid-cols-4">
            <TabsTrigger value="generate" className="flex items-center space-x-2">
              <Rocket className="h-4 w-4" />
              <span>Generate Strategy</span>
            </TabsTrigger>
            <TabsTrigger value="dashboard" className="flex items-center space-x-2">
              <BarChart3 className="h-4 w-4" />
              <span>Dashboard</span>
            </TabsTrigger>
            <TabsTrigger value="admin" className="flex items-center space-x-2">
              <Settings className="h-4 w-4" />
              <span>Admin Panel</span>
            </TabsTrigger>
            <TabsTrigger value="activity" className="flex items-center space-x-2">
              <Brain className="h-4 w-4" />
              <span>Activity</span>
            </TabsTrigger>
          </TabsList>

          {/* Generate Strategy Tab */}
          <TabsContent value="generate" className="space-y-6 mt-6">
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              {/* Input Form */}
              <div className="lg:col-span-2">
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center space-x-2">
                      <Rocket className="h-5 w-5 text-primary" />
                      <span>Product Description</span>
                    </CardTitle>
                    <CardDescription>
                      Describe your product in simple terms. Our AI agent will generate a complete marketing strategy.
                    </CardDescription>
                  </CardHeader>
                  <CardContent>
                    <ProductInputForm />
                  </CardContent>
                </Card>
              </div>

              {/* Agent Status */}
              <div>
                <AgentStatusCard />
              </div>
            </div>

            {/* Strategy Results */}
            <StrategyDisplay />
          </TabsContent>

          {/* Dashboard Tab */}
          <TabsContent value="dashboard" className="space-y-6 mt-6">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <PerformanceCharts />
            </div>
          </TabsContent>

          {/* Admin Panel Tab */}
          <TabsContent value="admin" className="space-y-6 mt-6">
            <AdminPanel />
          </TabsContent>

          {/* Activity Tab */}
          <TabsContent value="activity" className="space-y-6 mt-6">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center space-x-2">
                  <Brain className="h-5 w-5 text-primary" />
                  <span>Agent Activity Timeline</span>
                </CardTitle>
                <CardDescription>
                  Real-time log of agent actions and decisions
                </CardDescription>
              </CardHeader>
              <CardContent>
                <ActivityTimeline />
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </main>

      {/* Footer */}
      <footer className="border-t bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60 mt-12">
        <div className="container mx-auto px-4 py-6">
          <div className="flex items-center justify-between text-sm text-muted-foreground">
            <p>© 2024 AI Sales & Marketing Assistant. Transform ideas into revenue.</p>
            <div className="flex items-center space-x-4">
              <span>Status: {connectionStatus}</span>
              <span>•</span>
              <span>Version 1.0.0</span>
            </div>
          </div>
        </div>
      </footer>
    </div>
  )
}