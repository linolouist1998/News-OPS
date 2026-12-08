import logging
from pathlib import Path
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from app.database import add_subscriber, check_ready
from app.news_collector import NEWS_SOURCES, UpstreamError
from app.worker import run, validate_input

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
logger = logging.getLogger(__name__)
app = FastAPI(title='News OPS')
templates = Jinja2Templates(directory=str(Path(__file__).parent / 'templates'))


def render_page(request, message='', error='', status_code=200):
    return templates.TemplateResponse(request=request, name='index.html',
                                      context={'message': message, 'error': error, 'sources': NEWS_SOURCES},
                                      status_code=status_code)


@app.get('/', response_class=HTMLResponse)
def home(request: Request):
    return render_page(request)


@app.get('/healthz')
def health():
    return {'status': 'ok'}


@app.get('/readyz')
def readiness():
    try:
        check_ready()
    except Exception:
        return JSONResponse(status_code=503, content={'status': 'not_ready', 'database': 'unavailable'})
    return {'status': 'ready', 'database': 'ok'}


@app.post('/send-news', response_class=HTMLResponse)
def send_news(request: Request, email: str = Form(...), source: str = Form(...)):
    try:
        email = validate_input(email, source)
    except ValueError as exc:
        return render_page(request, error=str(exc), status_code=400)
    try:
        run(email, source)
        return render_page(request, message=f"{NEWS_SOURCES[source]['name']} digest accepted for delivery.")
    except UpstreamError as exc:
        logger.warning('Upstream failure: %s', exc)
        return render_page(request, error='A news, AI or email provider failed. Check logs.', status_code=502)
    except Exception as exc:
        logger.error('News delivery failed (%s)', type(exc).__name__)
        return render_page(request, error='Unable to send news. Check logs.', status_code=500)


@app.post('/subscribe', response_class=HTMLResponse)
def subscribe(request: Request, email: str = Form(...), source: str = Form(...)):
    try:
        email = validate_input(email, source)
    except ValueError as exc:
        return render_page(request, error=str(exc), status_code=400)
    try:
        created = add_subscriber(email, source)
        name = NEWS_SOURCES[source]['name']
        message = (f'Subscription registered for {name}. Pending manual approval.' if created
                   else f'A subscription for {name} already exists.')
        return render_page(request, message=message)
    except Exception as exc:
        logger.error('Subscription failed (%s)', type(exc).__name__)
        return render_page(request, error='Unable to save subscription. Check logs.', status_code=500)
