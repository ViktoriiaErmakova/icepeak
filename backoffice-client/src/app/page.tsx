'use client';
import ProtectedRoute from '@/components/ProtectedRoute';
import MainLayout from '@/components/MainLayout';
import { Card, Row, Col, Statistic, Button, Progress } from 'antd';
import { CalendarOutlined, TeamOutlined } from '@ant-design/icons';
import { Line } from '@ant-design/charts';
import { useTheme } from '@/contexts/ThemeContext';

const mockChartData = [
  { month: '1月', value: 800 },
  { month: '2月', value: 1200 },
  { month: '3月', value: 900 },
  { month: '4月', value: 450 },
  { month: '5月', value: 600 },
  { month: '6月', value: 450 },
  { month: '7月', value: 650 },
  { month: '8月', value: 450 },
  { month: '9月', value: 850 },
  { month: '10月', value: 900 },
  { month: '11月', value: 1150 },
  { month: '12月', value: 1000 },
];

const recentEvents = [
  { name: 'Java Meetup', participants: '323,234', color: '#52c41a' },
  { name: 'HR Community', participants: '323,234', color: '#ff4d4f' },
  { name: 'Code & Coffee', participants: '323,234', color: '#faad14' },
  { name: 'Pixel Talks', participants: '323,234', color: '#1890ff' },
  { name: 'Dev Sparks', participants: '323,234', color: '#722ed1' },
  { name: 'TechFlow', participants: '323,234', color: '#eb2f96' },
  { name: 'The Debug Club', participants: '323,234', color: '#f5222d' },
];

export default function Dashboard() {
  const { theme } = useTheme();

  const chartConfig = {
    data: mockChartData,
    xField: 'month',
    yField: 'value',
    smooth: true,
    color: theme === 'dark' ? '#69b7ff' : '#1890ff',
    point: {
      size: 4,
      shape: 'circle',
    },
    xAxis: {
      label: {
        style: {
          fill: theme === 'dark' ? '#ffffff' : '#000000',
        },
      },
    },
    yAxis: {
      label: {
        style: {
          fill: theme === 'dark' ? '#ffffff' : '#000000',
        },
      },
    },
  };

  return (
    <ProtectedRoute>
      <MainLayout>
        <div>
          {/* Event Header */}
          <Card style={{ marginBottom: '24px' }}>
            <Row align="middle" justify="space-between">
              <Col>
                <div>
                  <h2 style={{ margin: 0, color: '#52c41a' }}>
                    🟢 Java Meetup 2025
                  </h2>
                  <p
                    style={{
                      margin: 0,
                      color: 'var(--content-text)',
                      opacity: 0.7,
                    }}
                  >
                    17 Sep 16:00 - 20:00
                  </p>
                </div>
              </Col>
              <Col>
                <Row gutter={32}>
                  <Col>
                    <Statistic
                      title="Participants"
                      value={120}
                      prefix={<TeamOutlined />}
                    />
                  </Col>
                  <Col>
                    <Statistic title="Profiles" value={110} />
                  </Col>
                  <Col>
                    <Statistic
                      title="Matched"
                      value={104}
                      valueStyle={{ color: '#52c41a' }}
                    />
                  </Col>
                  <Col>
                    <Statistic
                      title="Unmatched"
                      value={6}
                      valueStyle={{ color: '#ff4d4f' }}
                    />
                  </Col>
                </Row>
              </Col>
              <Col>
                <Button type="primary" icon={<CalendarOutlined />}>
                  Finish event
                </Button>
              </Col>
            </Row>
            <Progress
              percent={87}
              showInfo={false}
              strokeColor="#52c41a"
              style={{ marginTop: '16px' }}
            />
          </Card>

          <Row gutter={24}>
            {/* Chart Section */}
            <Col span={16}>
              <Card title="Stores Sales Trend" style={{ height: '500px' }}>
                <Line {...chartConfig} height={400} />
              </Card>
            </Col>

            {/* Recent Events Section */}
            <Col span={8}>
              <Card title="Recent events" style={{ height: '500px' }}>
                <div
                  style={{
                    display: 'flex',
                    flexDirection: 'column',
                    gap: '12px',
                  }}
                >
                  {recentEvents.map((event, index) => (
                    <div
                      key={index}
                      style={{
                        display: 'flex',
                        alignItems: 'center',
                        gap: '12px',
                      }}
                    >
                      <div
                        style={{
                          width: '24px',
                          height: '24px',
                          borderRadius: '50%',
                          backgroundColor: event.color,
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'center',
                          color: 'white',
                          fontSize: '12px',
                          fontWeight: 'bold',
                        }}
                      >
                        {index + 1}
                      </div>
                      <div style={{ flex: 1 }}>
                        <div
                          style={{
                            fontWeight: '500',
                            color: 'var(--content-text)',
                          }}
                        >
                          {event.name}
                        </div>
                      </div>
                      <div
                        style={{
                          color: 'var(--content-text)',
                          opacity: 0.7,
                          fontSize: '14px',
                        }}
                      >
                        {event.participants}
                      </div>
                    </div>
                  ))}
                </div>
              </Card>
            </Col>
          </Row>
        </div>
      </MainLayout>
    </ProtectedRoute>
  );
}
