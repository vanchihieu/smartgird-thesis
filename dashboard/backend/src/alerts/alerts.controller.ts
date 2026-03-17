import { Controller, Get, Post, Patch, Body, Param, Query, ParseIntPipe } from '@nestjs/common';
import { ApiTags, ApiOperation } from '@nestjs/swagger';
import { AlertsService } from './alerts.service';
import { Alert } from './alert.entity';

@ApiTags('Alerts')
@Controller('alerts')
export class AlertsController {
  constructor(private svc: AlertsService) {}

  @Get()
  @ApiOperation({ summary: 'List all alerts with optional filters' })
  findAll(
    @Query('severity') severity?: string,
    @Query('label') label?: string,
    @Query('limit') limit?: number,
    @Query('unacknowledged') unacknowledged?: string,
  ) {
    return this.svc.findAll({
      severity,
      label,
      limit: limit ? Number(limit) : 100,
      acknowledged: unacknowledged === 'true' ? false : undefined,
    });
  }

  @Post()
  @ApiOperation({ summary: 'Create a new alert (called by ML API)' })
  create(@Body() body: Partial<Alert>) {
    return this.svc.create(body);
  }

  @Patch(':id/acknowledge')
  @ApiOperation({ summary: 'Acknowledge an alert' })
  acknowledge(@Param('id', ParseIntPipe) id: number) {
    return this.svc.acknowledge(id);
  }

  @Get('stats')
  @ApiOperation({ summary: 'Alert count grouped by severity' })
  stats() {
    return this.svc.getStats();
  }

  @Get('timeline')
  @ApiOperation({ summary: 'Hourly attack timeline for last N hours' })
  timeline(@Query('hours') hours?: number) {
    return this.svc.getRecentTimeline(hours ? Number(hours) : 24);
  }
}
