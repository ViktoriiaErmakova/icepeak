'use client';
import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import ProtectedRoute from '@/components/ProtectedRoute';
import MainLayout from '@/components/MainLayout';
import { Card, Table, Button, Tag, Space, Checkbox } from 'antd';
import {
  EyeOutlined,
  CalendarOutlined,
  UserOutlined,
  ReloadOutlined,
} from '@ant-design/icons';
import type { ColumnsType } from 'antd/es/table';
import { EventsAPI, ParticipantsAPI, Event, Participant } from '@/lib/api';

export default function EventsPage() {
  const [events, setEvents] = useState<Event[]>([]);
  const [participants, setParticipants] = useState<Participant[]>([]);
  const [loading, setLoading] = useState(true);
  const [activeOnly, setActiveOnly] = useState(false);
  const [pagination, setPagination] = useState({
    current: 1,
    pageSize: 10,
    total: 0,
    showSizeChanger: true,
    showQuickJumper: true,
    showTotal: (total: number, range: [number, number]) =>
      `${range[0]}-${range[1]} of ${total} events`,
  });
  const router = useRouter();

  const fetchEvents = async (
    page: number = pagination.current,
    pageSize: number = pagination.pageSize,
    activeFilter: boolean = activeOnly
  ) => {
    setLoading(true);

    try {
      const typeId = activeFilter ? 3 : undefined;
      const [eventsResponse, participantsData] = await Promise.all([
        EventsAPI.getEvents(page, pageSize, typeId),
        ParticipantsAPI.getParticipants(),
      ]);

      setEvents(eventsResponse.events);
      setParticipants(participantsData);
      setPagination((prev) => ({
        ...prev,
        current: eventsResponse.current_page,
        total: eventsResponse.total,
      }));
    } catch (error) {
      console.error('Error fetching events:', error);
      setEvents([]);
      setParticipants([]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchEvents();
  }, []);

  const handleTableChange = (paginationConfig: { current: number; pageSize: number }) => {
    const { current, pageSize } = paginationConfig;
    setPagination((prev) => ({ ...prev, current, pageSize }));
    fetchEvents(current, pageSize, activeOnly);
  };

  const handleActiveFilterChange = (checked: boolean) => {
    setActiveOnly(checked);
    setPagination((prev) => ({ ...prev, current: 1 })); // Сбросить на первую страницу
    fetchEvents(1, pagination.pageSize, checked);
  };

  const getParticipantCount = (eventId: number): number => {
    return participants.filter((p) => p.event_id === eventId).length;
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
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit',
      });
    } catch (error) {
      return dateString;
    }
  };

  const columns: ColumnsType<Event> = [
    {
      title: 'Event Name',
      dataIndex: 'name',
      key: 'name',
      render: (text: string) => (
        <div style={{ fontWeight: 500, color: 'var(--content-text)' }}>
          {text}
        </div>
      ),
    },
    {
      title: 'Date',
      dataIndex: 'event_time',
      key: 'event_time',
      render: (date: string) => (
        <Space>
          <CalendarOutlined />
          {formatDate(date)}
        </Space>
      ),
    },
    {
      title: 'Location',
      dataIndex: 'location',
      key: 'location',
      render: (text: string) => text || 'Not specified',
    },
    {
      title: 'Participants',
      dataIndex: 'id',
      key: 'participants_count',
      render: (eventId: number) => {
        const count = getParticipantCount(eventId);
        return (
          <Space>
            <UserOutlined />
            {count}
          </Space>
        );
      },
    },
    {
      title: 'Type',
      dataIndex: 'type_id',
      key: 'type_id',
      render: (typeId: number, record: Event) => (
        <Tag color={getEventTypeColor(typeId, record.type_name)}>
          {getEventTypeLabel(typeId, record.type_name)}
        </Tag>
      ),
    },
    {
      title: 'Actions',
      key: 'actions',
      render: (_, record: Event) => (
        <Button
          type="primary"
          icon={<EyeOutlined />}
          onClick={() => router.push(`/events/${record.id}`)}
          size="small"
        >
          View Details
        </Button>
      ),
    },
  ];

  return (
    <ProtectedRoute>
      <MainLayout>
        <div style={{ padding: '24px' }}>
          <Card
            title={
              <div
                style={{ display: 'flex', alignItems: 'center', gap: '8px' }}
              >
                <CalendarOutlined />
                <span>Events Management</span>
              </div>
            }
            extra={
              <Space>
                <Checkbox
                  checked={activeOnly}
                  onChange={(e) => handleActiveFilterChange(e.target.checked)}
                >
                  Active Events Only
                </Checkbox>
                <Button
                  icon={<ReloadOutlined />}
                  onClick={() =>
                    fetchEvents(
                      pagination.current,
                      pagination.pageSize,
                      activeOnly
                    )
                  }
                  loading={loading}
                >
                  Refresh
                </Button>
                <Button
                  type="primary"
                  onClick={() => router.push('/events/create')}
                >
                  Create Event
                </Button>
              </Space>
            }
          >
            <Table
              columns={columns}
              dataSource={events}
              rowKey="id"
              loading={loading}
              pagination={pagination}
              onChange={handleTableChange}
              scroll={{ x: 800 }}
              onRow={(record) => ({
                style: { cursor: 'pointer' },
                onClick: () => router.push(`/events/${record.id}`),
              })}
            />
          </Card>
        </div>
      </MainLayout>
    </ProtectedRoute>
  );
}
