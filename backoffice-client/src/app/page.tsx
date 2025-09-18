'use client';
import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import ProtectedRoute from '@/components/ProtectedRoute';
import MainLayout from '@/components/MainLayout';
import {
  Card,
  Row,
  Col,
  Statistic,
  Button,
  List,
  Tag,
  Space,
  Skeleton,
} from 'antd';
import {
  CalendarOutlined,
  TeamOutlined,
  EyeOutlined,
  UserOutlined,
} from '@ant-design/icons';
import { Column } from '@ant-design/charts';
import { useTheme } from '@/contexts/ThemeContext';
import { EventsAPI, ParticipantsAPI, Event, Participant } from '@/lib/api';
// import { TooltipItem } from '@antv/g2';

interface EventWithParticipants extends Event {
  participantsCount: number;
}

export default function Dashboard() {
  const { theme } = useTheme();
  const router = useRouter();
  const [loading, setLoading] = useState(true);
  const [events, setEvents] = useState<Event[]>([]);
  const [participants, setParticipants] = useState<Participant[]>([]);
  const [eventsWithParticipants, setEventsWithParticipants] = useState<
    EventWithParticipants[]
  >([]);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    setLoading(true);

    try {
      const [eventsResponse, participantsData] = await Promise.all([
        EventsAPI.getEvents(1, 100), // Get first 100 events to have more data
        ParticipantsAPI.getParticipants(),
      ]);

      setEvents(eventsResponse.events);
      setParticipants(participantsData);

      // Calculate participants count for each event
      const eventsWithCounts = eventsResponse.events.map((event) => ({
        ...event,
        participantsCount: participantsData.filter(
          (p) => p.event_id === event.id
        ).length,
      }));

      setEventsWithParticipants(eventsWithCounts);
    } catch {
      // Silent error handling for demo
    } finally {
      setLoading(false);
    }
  };

  const getEventTypeLabel = (typeId: number | null | undefined): string => {
    switch (typeId) {
      case 1:
        return 'New Event';
      case 2:
        return 'Finished';
      case 3:
        return 'Active';
      default:
        return 'Unknown';
    }
  };

  const getEventTypeColor = (typeId: number | null | undefined): string => {
    switch (typeId) {
      case 1:
        return 'orange';
      case 2:
        return 'blue';
      case 3:
        return 'green';
      default:
        return 'gray';
    }
  };

  // Prepare chart data - participants by events (10 most recent events)
  const getChartData = () => {
    return eventsWithParticipants
      .sort(
        (a, b) =>
          new Date(b.event_time).getTime() - new Date(a.event_time).getTime()
      ) // Sort by event date descending
      .slice(0, 10) // Take 10 most recent events
      .reverse() // Reverse for better chart display (oldest to newest)
      .map((event) => ({
        eventName:
          event.name.length > 15
            ? event.name.substring(0, 15) + '...'
            : event.name,
        participants: event.participantsCount,
        fullName: event.name,
      }));
  };

  // Get total statistics
  const totalEvents = events.length;
  const totalParticipants = participants.length;
  const activeEvents = events.filter((e) => e.type_id === 3).length;
  const newEvents = events.filter((e) => e.type_id === 1).length;

  const chartConfig = {
    data: getChartData(),
    xField: 'eventName',
    yField: 'participants',
    color: '#1890ff',
    columnStyle: {
      radius: [4, 4, 0, 0],
    },
    label: {
      position: 'middle' as const,
      style: {
        fill: '#FFFFFF',
        opacity: 0.8,
        fontWeight: 'bold',
      },
    },
    xAxis: {
      label: {
        style: {
          fill: theme === 'dark' ? '#ffffff' : '#000000',
          fontSize: 10,
        },
        autoRotate: true,
      },
    },
    yAxis: {
      label: {
        style: {
          fill: theme === 'dark' ? '#ffffff' : '#000000',
        },
      },
      title: {
        text: 'Participants',
        style: {
          fill: theme === 'dark' ? '#ffffff' : '#000000',
        },
      },
    },
    tooltip: {
      fields: ['eventName', 'participants'],
      formatter: (datum: { eventName: string; participants: number }) => {
        return {
          name: 'Participants',
          value: datum.participants,
        };
      },
      title: (datum: {
        fullName?: string;
        eventName: string;
        participants: number;
      }) => datum?.fullName || datum?.eventName || 'Event',
    },
  };

  if (loading) {
    return (
      <ProtectedRoute>
        <MainLayout>
          <div style={{ padding: '24px' }}>
            {/* Statistics Header Skeleton */}
            <Row gutter={24} style={{ marginBottom: '24px' }}>
              <Col span={6}>
                <Card>
                  <Skeleton.Input active style={{ width: '100%' }} />
                  <Skeleton.Input
                    active
                    style={{ width: '60%', marginTop: '8px' }}
                    size="small"
                  />
                </Card>
              </Col>
              <Col span={6}>
                <Card>
                  <Skeleton.Input active style={{ width: '100%' }} />
                  <Skeleton.Input
                    active
                    style={{ width: '60%', marginTop: '8px' }}
                    size="small"
                  />
                </Card>
              </Col>
              <Col span={6}>
                <Card>
                  <Skeleton.Input active style={{ width: '100%' }} />
                  <Skeleton.Input
                    active
                    style={{ width: '60%', marginTop: '8px' }}
                    size="small"
                  />
                </Card>
              </Col>
              <Col span={6}>
                <Card>
                  <Skeleton.Input active style={{ width: '100%' }} />
                  <Skeleton.Input
                    active
                    style={{ width: '60%', marginTop: '8px' }}
                    size="small"
                  />
                </Card>
              </Col>
            </Row>

            <Row gutter={24}>
              {/* Chart Section Skeleton */}
              <Col span={16}>
                <Card title="Loading chart..." style={{ height: '500px' }}>
                  <Skeleton active paragraph={{ rows: 8 }} />
                </Card>
              </Col>

              {/* Events List Section Skeleton */}
              <Col span={8}>
                <Card title="Loading events..." style={{ height: '500px' }}>
                  <div style={{ padding: '16px 0' }}>
                    {[...Array(6)].map((_, index) => (
                      <div key={index} style={{ marginBottom: '16px' }}>
                        <Skeleton.Input active style={{ width: '80%' }} />
                        <Skeleton.Input
                          active
                          style={{ width: '60%', marginTop: '4px' }}
                          size="small"
                        />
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

  return (
    <ProtectedRoute>
      <MainLayout>
        <div style={{ padding: '24px' }}>
          {/* Statistics Header */}
          <Row gutter={24} style={{ marginBottom: '24px' }}>
            <Col span={6}>
              <Card>
                <Statistic
                  title="Total Events"
                  value={totalEvents}
                  prefix={<CalendarOutlined />}
                  valueStyle={{ color: '#1890ff' }}
                />
              </Card>
            </Col>
            <Col span={6}>
              <Card>
                <Statistic
                  title="Total Participants"
                  value={totalParticipants}
                  prefix={<TeamOutlined />}
                  valueStyle={{ color: '#52c41a' }}
                />
              </Card>
            </Col>
            <Col span={6}>
              <Card>
                <Statistic
                  title="Active Events"
                  value={activeEvents}
                  prefix={<CalendarOutlined />}
                  valueStyle={{ color: '#52c41a' }}
                />
              </Card>
            </Col>
            <Col span={6}>
              <Card>
                <Statistic
                  title="New Events"
                  value={newEvents}
                  prefix={<CalendarOutlined />}
                  valueStyle={{ color: '#fa8c16' }}
                />
              </Card>
            </Col>
          </Row>

          <Row gutter={24}>
            {/* Chart Section */}
            <Col span={16}>
              <Card
                title="Participants by Events (10 Recent)"
                style={{ height: '500px' }}
              >
                <Column {...chartConfig} height={400} />
              </Card>
            </Col>

            {/* Events List Section */}
            <Col span={8}>
              <Card
                title="Recent Events"
                style={{ height: '500px' }}
                bodyStyle={{
                  height: '430px',
                  overflow: 'hidden',
                  padding: '16px',
                }}
                extra={
                  <Button type="link" onClick={() => router.push('/events')}>
                    View All
                  </Button>
                }
              >
                <div style={{ height: '100%', overflowY: 'auto' }}>
                  <List
                    dataSource={
                      eventsWithParticipants
                        .sort(
                          (a, b) =>
                            new Date(b.event_time).getTime() -
                            new Date(a.event_time).getTime()
                        ) // Sort by event date descending
                        .slice(0, 10) // Take 10 most recent
                    }
                    renderItem={(event) => (
                      <List.Item
                        style={{ cursor: 'pointer' }}
                        onClick={() => router.push(`/events/${event.id}`)}
                        actions={[
                          <Button
                            key="view"
                            type="text"
                            icon={<EyeOutlined />}
                            size="small"
                          />,
                        ]}
                      >
                        <List.Item.Meta
                          title={
                            <Space>
                              <span style={{ fontSize: '14px' }}>
                                {event.name}
                              </span>
                              <Tag color={getEventTypeColor(event.type_id)}>
                                {getEventTypeLabel(event.type_id)}
                              </Tag>
                            </Space>
                          }
                          description={
                            <Space direction="vertical" size={2}>
                              <Space size={8}>
                                <UserOutlined style={{ fontSize: '12px' }} />
                                <span style={{ fontSize: '12px' }}>
                                  {event.participantsCount} participants
                                </span>
                              </Space>
                              <Space size={8}>
                                <CalendarOutlined
                                  style={{ fontSize: '12px' }}
                                />
                                <span
                                  style={{
                                    fontSize: '12px',
                                    color: 'var(--content-text)',
                                    opacity: 0.7,
                                  }}
                                >
                                  {new Date(
                                    event.event_time
                                  ).toLocaleDateString('en-US', {
                                    month: 'short',
                                    day: 'numeric',
                                    hour: '2-digit',
                                    minute: '2-digit',
                                  })}
                                </span>
                              </Space>
                            </Space>
                          }
                        />
                      </List.Item>
                    )}
                  />
                </div>
              </Card>
            </Col>
          </Row>
        </div>
      </MainLayout>
    </ProtectedRoute>
  );
}
