'use client';
import { useState } from 'react';
import { useRouter } from 'next/navigation';
import ProtectedRoute from '@/components/ProtectedRoute';
import MainLayout from '@/components/MainLayout';
import { Card, Form, Input, Button, DatePicker, Select, Space } from 'antd';
import {
  ArrowLeftOutlined,
  CalendarOutlined,
  SaveOutlined,
} from '@ant-design/icons';
import { EventsAPI } from '@/lib/api';
import dayjs from 'dayjs';

const { Option } = Select;

export default function CreateEventPage() {
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const router = useRouter();

  const handleSubmit = async (values: any) => {
    setLoading(true);

    try {
      const eventData = {
        name: values.name,
        event_time: values.event_time.format('YYYY-MM-DDTHH:mm:ss'),
        type_id: 1, // New Event
      };
      await EventsAPI.createEvent(eventData);
      router.push('/events');
    } catch (error) {
      // console.error('Error creating event:', error);
      // Silent error handling for demo
    } finally {
      setLoading(false);
    }
  };

  const handleCancel = () => {
    router.push('/events');
  };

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
                <span>Create New Event</span>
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
                    Create Event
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
