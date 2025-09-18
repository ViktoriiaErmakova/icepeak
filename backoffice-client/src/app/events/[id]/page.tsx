'use client';
import { useState, useEffect } from 'react';
import { useRouter, useParams } from 'next/navigation';
import ProtectedRoute from '@/components/ProtectedRoute';
import MainLayout from '@/components/MainLayout';
import {
  Card,
  Button,
  Tag,
  Space,
  Descriptions,
  Spin,
  Row,
  Col,
  Statistic,
  Divider,
  Modal,
  Table,
} from 'antd';
import {
  ArrowLeftOutlined,
  CalendarOutlined,
  UserOutlined,
  EnvironmentOutlined,
  InfoCircleOutlined,
  TeamOutlined,
  ReloadOutlined,
  EditOutlined,
  DeleteOutlined,
  PlayCircleOutlined,
  StopOutlined,
} from '@ant-design/icons';
import { EventsAPI, ParticipantsAPI, Event, Participant } from '@/lib/api';

export default function EventDetailPage() {
  const [event, setEvent] = useState<Event | null>(null);
  const [participants, setParticipants] = useState<Participant[]>([]);
  const [loading, setLoading] = useState(true);
  const [participantsLoading, setParticipantsLoading] = useState(true);
  const router = useRouter();
  const params = useParams();
  const eventId = params.id as string;

  const fetchEventDetails = async () => {
    setLoading(true);

    try {
      const data = await EventsAPI.getEventById(eventId);
      setEvent(data);
    } catch (_error) {
      // console.error('Error fetching event details:', error);
      setEvent(null);
    } finally {
      setLoading(false);
    }
  };

  const fetchParticipants = async () => {
    setParticipantsLoading(true);

    try {
      const data = await ParticipantsAPI.getParticipantsByEventId(eventId);
      setParticipants(data);
    } catch (error) {
      // console.error('Error fetching participants:', error);
      setParticipants([]);
    } finally {
      setParticipantsLoading(false);
    }
  };

  const handleDeleteEvent = async () => {
    if (!event) return;

    Modal.confirm({
      title: 'Delete Event',
      content: `Are you sure you want to delete "${event.name}"? This action cannot be undone.`,
      okText: 'Delete',
      okType: 'danger',
      cancelText: 'Cancel',
      onOk: async () => {
        try {
          await EventsAPI.deleteEvent(event.id);
          router.push('/events');
        } catch (error) {
          // console.error('Error deleting event:', error);
          // Silent error for demo
        }
      },
    });
  };

  const handleStartEvent = async () => {
    if (!event) return;

    try {
      const response = await EventsAPI.updateEvent(event.id, { type_id: 3 }); // Set to Active
      fetchEventDetails(); // Refresh event data
    } catch (error) {
      // console.error('Error starting event:', error);
      // Silent error for demo
    }
  };

  const handleFinishEvent = async () => {
    if (!event) return;

    Modal.confirm({
      title: 'Finish Event',
      content: `Are you sure you want to finish "${event.name}"? This will mark it as completed.`,
      okText: 'Finish',
      okType: 'primary',
      cancelText: 'Cancel',
      onOk: async () => {
        try {
          const response = await EventsAPI.updateEvent(event.id, {
            type_id: 2,
          }); // Set to Finished
          fetchEventDetails(); // Refresh event data
        } catch (error) {
          // console.error('Error finishing event:', error);
          // Silent error for demo
        }
      },
    });
  };

  const getEventTypeLabel = (
    typeId: number | null | undefined,
    typeName?: string
  ): string => {
    // Используем type_name из API если есть, иначе маппим по ID
    if (typeName) {
      switch (typeName) {
        case 'newevent':
          return 'New Event';
        case 'active':
          return 'Active';
        case 'meetup_in_chaos_blockchain':
          return 'Finished';
        default:
          return typeName;
      }
    }

    // Fallback по ID
    switch (typeId) {
      case 1:
        return 'New Event';
      case 2:
        return 'Finished';
      case 3:
        return 'Active';
      case null:
      case undefined:
        return 'No Type';
      default:
        return 'Unknown';
    }
  };

  const getEventTypeColor = (
    typeId: number | null | undefined,
    typeName?: string
  ): string => {
    // Используем type_name из API если есть
    if (typeName) {
      switch (typeName) {
        case 'newevent':
          return 'orange';
        case 'active':
          return 'green';
        case 'meetup_in_chaos_blockchain':
          return 'blue';
        default:
          return 'default';
      }
    }

    // Fallback по ID
    switch (typeId) {
      case 1:
        return 'orange';
      case 2:
        return 'blue';
      case 3:
        return 'green';
      case null:
      case undefined:
        return 'gray';
      default:
        return 'default';
    }
  };

  useEffect(() => {
    if (eventId) {
      fetchEventDetails();
      fetchParticipants();
    }
  }, [eventId]);

  const getStatusColor = (status: string) => {
    switch (status?.toLowerCase()) {
      case 'active':
      case 'ongoing':
        return 'green';
      case 'completed':
        return 'blue';
      case 'cancelled':
        return 'red';
      case 'pending':
        return 'orange';
      default:
        return 'default';
    }
  };

  const formatDate = (dateString: string) => {
    try {
      return new Date(dateString).toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit',
      });
    } catch (error) {
      return dateString;
    }
  };

  if (loading) {
    return (
      <ProtectedRoute>
        <MainLayout>
          <div
            style={{
              display: 'flex',
              justifyContent: 'center',
              alignItems: 'center',
              minHeight: '400px',
            }}
          >
            <Spin size="large" />
          </div>
        </MainLayout>
      </ProtectedRoute>
    );
  }

  if (!event) {
    return (
      <ProtectedRoute>
        <MainLayout>
          <div style={{ padding: '24px' }}>
            <Card>
              <div style={{ textAlign: 'center', padding: '40px' }}>
                <InfoCircleOutlined
                  style={{ fontSize: '48px', color: '#faad14' }}
                />
                <h2 style={{ marginTop: '16px' }}>Event not found</h2>
                <Button type="primary" onClick={() => router.push('/events')}>
                  Back to Events
                </Button>
              </div>
            </Card>
          </div>
        </MainLayout>
      </ProtectedRoute>
    );
  }

  return (
    <ProtectedRoute>
      <MainLayout>
        <div style={{ padding: '24px' }}>
          <div style={{ marginBottom: '24px' }}>
            <Button
              icon={<ArrowLeftOutlined />}
              onClick={() => router.push('/events')}
              style={{ marginBottom: '16px' }}
            >
              Back to Events
            </Button>
          </div>

          <Row gutter={24}>
            {/* Main Event Info */}
            <Col span={16}>
              <Card
                title={
                  <div
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '12px',
                    }}
                  >
                    <CalendarOutlined />
                    <span>{event.name}</span>
                    <Tag
                      color={getEventTypeColor(event.type_id, event.type_name)}
                    >
                      {getEventTypeLabel(event.type_id, event.type_name)}
                    </Tag>
                  </div>
                }
              >
                <Descriptions column={1} size="middle">
                  <Descriptions.Item
                    label={
                      <>
                        <CalendarOutlined /> Date
                      </>
                    }
                  >
                    {formatDate(event.event_time)}
                  </Descriptions.Item>

                  <Descriptions.Item
                    label={
                      <>
                        <EnvironmentOutlined /> Location
                      </>
                    }
                  >
                    {event.location || 'Not specified'}
                  </Descriptions.Item>

                  <Descriptions.Item
                    label={
                      <>
                        <InfoCircleOutlined /> Description
                      </>
                    }
                  >
                    <div style={{ whiteSpace: 'pre-wrap' }}>
                      {event.description || 'No description available'}
                    </div>
                  </Descriptions.Item>

                  {event.organizer && (
                    <Descriptions.Item label="Organizer">
                      {event.organizer}
                    </Descriptions.Item>
                  )}
                </Descriptions>

                {event.tags && event.tags.length > 0 && (
                  <>
                    <Divider />
                    <div>
                      <strong>Tags:</strong>
                      <div style={{ marginTop: '8px' }}>
                        {event.tags.map((tag, index) => (
                          <Tag key={index} style={{ margin: '2px' }}>
                            {tag}
                          </Tag>
                        ))}
                      </div>
                    </div>
                  </>
                )}
              </Card>
            </Col>

            {/* Statistics */}
            <Col span={8}>
              <Card title="Event Statistics">
                <Space
                  direction="vertical"
                  style={{ width: '100%' }}
                  size="large"
                >
                  <Statistic
                    title="Current Participants"
                    value={participants.length}
                    prefix={<UserOutlined />}
                    valueStyle={{ color: '#1890ff' }}
                  />

                  {event.max_participants && (
                    <Statistic
                      title="Max Participants"
                      value={event.max_participants}
                      prefix={<TeamOutlined />}
                    />
                  )}

                  {event.max_participants && (
                    <div>
                      <div style={{ marginBottom: '8px' }}>
                        <strong>Capacity:</strong>
                      </div>
                      <div
                        style={{
                          width: '100%',
                          height: '20px',
                          backgroundColor: '#f0f0f0',
                          borderRadius: '10px',
                          overflow: 'hidden',
                        }}
                      >
                        <div
                          style={{
                            height: '100%',
                            width: `${Math.min((participants.length / event.max_participants) * 100, 100)}%`,
                            backgroundColor: '#1890ff',
                            transition: 'width 0.3s ease',
                          }}
                        />
                      </div>
                      <div
                        style={{
                          marginTop: '4px',
                          fontSize: '12px',
                          color: '#666',
                        }}
                      >
                        {participants.length} / {event.max_participants}{' '}
                        participants
                      </div>
                    </div>
                  )}
                </Space>
              </Card>

              <Card title="Actions" style={{ marginTop: '16px' }} size="small">
                <Space direction="vertical" style={{ width: '100%' }}>
                  {/* Start Event button - only for New Events */}
                  {event.type_id === 1 && (
                    <Button
                      type="primary"
                      icon={<PlayCircleOutlined />}
                      block
                      onClick={handleStartEvent}
                    >
                      Start Event
                    </Button>
                  )}

                  {/* Edit Event button - for New Events and Active Events */}
                  {(event.type_id === 1 || event.type_id === 3) && (
                    <Button
                      type="primary"
                      icon={<EditOutlined />}
                      block
                      onClick={() => router.push(`/events/${event.id}/edit`)}
                    >
                      Edit Event
                    </Button>
                  )}

                  {/* Finish Event button - only for Active Events */}
                  {event.type_id === 3 && (
                    <Button
                      icon={<StopOutlined />}
                      block
                      onClick={handleFinishEvent}
                    >
                      Finish Event
                    </Button>
                  )}

                  <Button
                    icon={<UserOutlined />}
                    block
                    onClick={() => {
                      const participantsSection = document.querySelector(
                        '[data-participants-table]'
                      );
                      if (participantsSection) {
                        participantsSection.scrollIntoView({
                          behavior: 'smooth',
                        });
                      }
                    }}
                  >
                    View Participants ({participants.length})
                  </Button>

                  <Button
                    icon={<ReloadOutlined />}
                    block
                    onClick={fetchEventDetails}
                    loading={loading}
                  >
                    Refresh Data
                  </Button>

                  <Button
                    icon={<DeleteOutlined />}
                    danger
                    block
                    onClick={handleDeleteEvent}
                  >
                    Delete Event
                  </Button>
                </Space>
              </Card>
            </Col>
          </Row>

          {/* Participants Table */}
          <Row style={{ marginTop: '24px' }} data-participants-table>
            <Col span={24}>
              <Card
                title={`Event Participants (${participants.length})`}
                loading={participantsLoading}
              >
                <Table
                  dataSource={participants}
                  rowKey="id"
                  pagination={false}
                  columns={[
                    {
                      title: 'Participant ID',
                      dataIndex: 'id',
                      key: 'id',
                      width: 120,
                    },
                    {
                      title: 'User Name',
                      dataIndex: 'user_name',
                      key: 'user_name',
                      render: (name: string) => (
                        <span style={{ fontWeight: 500 }}>{name}</span>
                      ),
                    },
                    {
                      title: 'User ID',
                      dataIndex: 'user_id',
                      key: 'user_id',
                      width: 100,
                    },
                    {
                      title: 'Status',
                      dataIndex: 'status_name',
                      key: 'status_name',
                      render: (status: string) => (
                        <Tag color={status ? 'green' : 'default'}>
                          {status || 'No Status'}
                        </Tag>
                      ),
                      width: 120,
                    },
                  ]}
                  locale={{
                    emptyText: 'No participants found for this event',
                  }}
                />
              </Card>
            </Col>
          </Row>
        </div>
      </MainLayout>
    </ProtectedRoute>
  );
}
