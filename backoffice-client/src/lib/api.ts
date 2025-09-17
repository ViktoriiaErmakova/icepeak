import axios from 'axios';

const API_BASE_URL = '';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// console.log('📡 API Client configured with baseURL:', API_BASE_URL);

// Event interfaces
export interface Event {
  id: number;
  name: string;
  event_time: string;
  type_id?: number;
  type_name?: string;
  description?: string;
  location?: string;
  participants_count?: number;
  status?: string;
  created_at?: string;
  updated_at?: string;
  organizer?: string;
  max_participants?: number;
  tags?: string[];
}

export interface Participant {
  id: number;
  event_id: number;
  event_name: string;
  user_id: number;
  user_name: string;
  status_id?: number;
  status_name?: string;
}

export interface EventsResponse {
  events: Event[];
  total: number;
  pages: number;
  current_page: number;
}

export interface CreateEventResponse {
  event: Event;
  message: string;
}

export interface UpdateEventResponse {
  event: Event;
  message: string;
}

export class EventsAPI {
  static async getEvents(
    page: number = 1, 
    perPage: number = 10, 
    typeId?: number
  ): Promise<EventsResponse> {
    const params: any = {
      page,
      per_page: perPage
    };
    
    if (typeId !== undefined) {
      params.type_id = typeId;
    }
    
    const queryString = new URLSearchParams(params).toString();
    // console.log(`🚀 Making request to /api/events/?${queryString}`);
    
    const res = await apiClient.get('/api/events/', { params });
    // console.log('✅ Response received:', res.data);
    
    return {
      events: res.data.events || [],
      total: res.data.total || 0,
      pages: res.data.pages || 0,
      current_page: res.data.current_page || page
    };
  }

  static async getEventById(id: string | number): Promise<Event> {
    const res = await apiClient.get(`/api/events/${id}`);
    return res.data;
  }

  static createEvent(eventData: Partial<Event>): Promise<CreateEventResponse> {
    return apiClient.post('/api/events/', eventData).then((res) => res.data);
  }

  static updateEvent(
    id: string | number,
    eventData: Partial<Event>
  ): Promise<UpdateEventResponse> {
    return apiClient
      .put(`/api/events/${id}`, eventData)
      .then((res) => res.data);
  }

  static deleteEvent(id: string | number): Promise<void> {
    return apiClient.delete(`/api/events/${id}`).then(() => {});
  }
}

export class ParticipantsAPI {
  static async getParticipants(): Promise<Participant[]> {
    // console.log('🚀 Making request to /api/participants/');
    const res = await apiClient.get('/api/participants/');
    // console.log('✅ Participants response received:', res.data);
    return res.data.participants || res.data;
  }

  static async getParticipantsByEventId(eventId: string | number): Promise<Participant[]> {
    const allParticipants = await this.getParticipants();
    return allParticipants.filter(participant => participant.event_id === Number(eventId));
  }
}
