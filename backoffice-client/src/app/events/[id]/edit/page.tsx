'use client';
import { useState, useEffect } from 'react';
import { useRouter, useParams } from 'next/navigation';
import ProtectedRoute from '@/components/ProtectedRoute';
import MainLayout from '@/components/MainLayout';
import { Card, Form, Input, Button, DatePicker, Space, Spin } from 'antd';
import {
  ArrowLeftOutlined,
  CalendarOutlined,
  SaveOutlined,
} from '@ant-design/icons';
import { EventsAPI, Event } from '@/lib/api';
import dayjs from 'dayjs';

export default function EditEventPage() {
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const [initialLoading, setInitialLoading] = useState(true);
  const [event, setEvent] = useState<Event | null>(null);
  const router = useRouter();
  const params = useParams();
  const eventId = params.id as string;

  useEffect(() => {
    if (eventId) {
      fetchEventDetails();
    }
  }, [eventId]);

  const fetchEventDetails = async () => {
    setInitialLoading(true);

    try {
      const data = await EventsAPI.getEventById(eventId);
      setEvent(data);

      // Pre-fill form with event data
      form.setFieldsValue({
        name: data.name,
        event_time: data.event_time ? dayjs(data.event_time) : null,
      });
    } catch (error) {
      // console.error('Error fetching event details:', error);
      router.push('/events');
    } finally {
      setInitialLoading(false);
    }
  };

  const handleSubmit = async (values: { name: string; event_time: any }) => {
    if (!event) return;

    setLoading(true);

    try {
      const eventData = {
        name: values.name,
        event_time: values.event_time.format('YYYY-MM-DDTHH:mm:ss'),
      };

      // console.log('Updating event with data:', eventData);

      const response = await EventsAPI.updateEvent(event.id, eventData);

      // console.log('Event updated:', response.event);

      // Redirect back to event details
      router.push(`/events/${event.id}`);
    } catch (error) {
      // console.error('Error updating event:', error);
      // Silent error handling for demo
    } finally {
      setLoading(false);
    }
  };

  const handleCancel = () => {
    router.push(`/events/${eventId}`);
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

  if (initialLoading) {
    return (
      <ProtectedRoute>
        <MainLayout>
          <div style={{ padding: '24px', textAlign: 'center' }}>
            <Spin size="large" />
            <p style={{ marginTop: '16px' }}>Loading event details...</p>
          </div>
        </MainLayout>
      </ProtectedRoute>
    );
  }

  if (!event) {
    return (
      <ProtectedRoute>
        <MainLayout>
          <div style={{ padding: '24px', textAlign: 'center' }}>
            <p>Event not found</p>
            <Button onClick={() => router.push('/events')}>
              Back to Events
            </Button>
          </div>
        </MainLayout>
      </ProtectedRoute>
    );
  }

  // Only allow editing for New Events (1) and Active Events (3)
  if (event.type_id !== 1 && event.type_id !== 3) {
    return (
      <ProtectedRoute>
        <MainLayout>
          <div style={{ padding: '24px', textAlign: 'center' }}>
            <p>
              This event cannot be edited (Status:{' '}
              {getEventTypeLabel(event.type_id)})
            </p>
            <Button onClick={() => router.push(`/events/${eventId}`)}>
              Back to Event Details
            </Button>
          </div>
        </MainLayout>
      </ProtectedRoute>
    );
  }

  return (
    <ProtectedRoute>
      <MainLayout>
        <div style={{ padding: '24px' }}>
          <Card
            title={
              <div
                style={{ display: 'flex', alignItems: 'center', gap: '12px' }}
              >
                <Button
                  type="text"
                  icon={<ArrowLeftOutlined />}
                  onClick={handleCancel}
                  style={{ marginRight: '8px' }}
                >
                  Back
                </Button>
                <CalendarOutlined />
                <span>Edit Event: {event.name}</span>
              </div>
            }
          >
            <Form
              form={form}
              layout="vertical"
              onFinish={handleSubmit}
              style={{ maxWidth: '600px' }}
            >
              <Form.Item
                name="name"
                label="Event Name"
                rules={[
                  { required: true, message: 'Please enter event name' },
                  {
                    min: 3,
                    message: 'Event name must be at least 3 characters',
                  },
                ]}
              >
                <Input placeholder="Enter event name" size="large" />
              </Form.Item>

              <Form.Item
                name="event_time"
                label="Event Date & Time"
                rules={[
                  {
                    required: true,
                    message: 'Please select event date and time',
                  },
                ]}
              >
                <DatePicker
                  showTime
                  format="YYYY-MM-DD HH:mm"
                  placeholder="Select date and time"
                  size="large"
                  style={{ width: '100%' }}
                  disabledDate={(current) => {
                    // Disable past dates
                    return current && current < dayjs().startOf('day');
                  }}
                />
              </Form.Item>

              <Form.Item style={{ marginTop: '32px' }}>
                <Space>
                  <Button
                    type="primary"
                    htmlType="submit"
                    loading={loading}
                    icon={<SaveOutlined />}
                    size="large"
                  >
                    Update Event
                  </Button>
                  <Button onClick={handleCancel} size="large">
                    Cancel
                  </Button>
                </Space>
              </Form.Item>
            </Form>
          </Card>
        </div>
      </MainLayout>
    </ProtectedRoute>
  );
}
