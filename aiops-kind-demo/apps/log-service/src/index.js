import express from 'express';
import morgan from 'morgan';
import pino from 'pino';
import { nanoid } from 'nanoid';

const app = express();
const logger = pino({
  level: process.env.LOG_LEVEL || 'info',
  transport: process.env.NODE_ENV === 'production'
    ? undefined
    : {
        target: 'pino-pretty',
        options: { translateTime: 'SYS:standard' }
      }
});

app.use(express.json({ limit: '1mb' }));
app.use(
  morgan('combined', {
    stream: {
      write: message => logger.info({ component: 'http', message: message.trim() })
    }
  })
);

const latencyBuckets = [25, 50, 100, 250, 500, 1000];

function emitStructuredLog(event) {
  const payload = {
    traceId: nanoid(10),
    service: 'log-stream-service',
    env: process.env.RUNTIME_ENV || 'dev',
    ...event,
    ts: new Date().toISOString()
  };

  // eslint-disable-next-line no-console
  console.log(JSON.stringify(payload));
}

app.get('/healthz', (_req, res) => {
  res.json({ status: 'ok', service: 'log-stream-service' });
});

app.get('/synthetic-traffic', (_req, res) => {
  const latency = latencyBuckets[Math.floor(Math.random() * latencyBuckets.length)];
  const status = Math.random() > 0.9 ? 500 : 200;

  emitStructuredLog({
    event: 'request.synthetic',
    latencyMs: latency,
    statusCode: status,
    message: status === 200 ? 'Synthetic request succeeded' : 'Synthetic failure'
  });

  const body = { latency, status };
  res.status(status).json(body);
});

app.post('/ingest', (req, res) => {
  const { service = 'unknown', level = 'info', message = '', ...rest } = req.body || {};

  emitStructuredLog({
    event: 'request.ingest',
    level,
    service,
    message,
    payload: rest
  });

  res.status(202).json({ status: 'accepted' });
});

const port = process.env.PORT || 8080;
app.listen(port, () => {
  logger.info(`log-stream-service listening on ${port}`);
});
