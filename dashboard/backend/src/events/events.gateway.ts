import {
  WebSocketGateway,
  WebSocketServer,
  OnGatewayInit,
} from '@nestjs/websockets';
import { Server } from 'socket.io';

@WebSocketGateway({ cors: { origin: '*' } })
export class EventsGateway implements OnGatewayInit {
  @WebSocketServer()
  server: Server;

  afterInit() {
    console.log('WebSocket gateway initialized');
  }

  /** Broadcast new alert to all connected dashboard clients. */
  emitAlert(alert: any) {
    this.server.emit('new_alert', alert);
  }

  /** Broadcast live metrics update. */
  emitMetricsUpdate(metrics: any) {
    this.server.emit('metrics_update', metrics);
  }
}
