# Static shell of SOLAR Studio: mounts and the portal routes. server.py calls
# install(app,ROOT,STATIC) after its FastAPI app exists. It uses only arguments
# and FastAPI, never names from server.py, so a deployment without the git
# checkout can import this file unchanged and call install() the same way.
from fastapi import Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

class SiteStatic(StaticFiles):
    """Static files; sw.js is granted the site scope so it can answer /studio/."""
    async def get_response(self,path,scope):
        response=await super().get_response(path,scope)
        if path=='sw.js':response.headers['Service-Worker-Allowed']='/'
        return response

def install(app,root,static):
    """Mount static files and the deck, then "/", "/portal/" and "/studio/"."""
    def studio_response():return FileResponse(static/'index.html',headers={'Cache-Control':'no-store'})
    def portal_response():return FileResponse(static/'portal.html',headers={'Cache-Control':'no-store'})
    def presentation_deployed():return (root/'presentation/index.html').is_file()
    app.mount('/static',SiteStatic(directory=static),name='static')
    if presentation_deployed():
        # A mount, so /presentation/ and /presentation/index.html both still work.
        app.mount('/presentation',StaticFiles(directory=root/'presentation',html=True),name='presentation')
    # Opening a port should land on a chooser, not straight in Studio. "/" and
    # "/portal/" show the portal (Studio itself when the deck was not deployed).
    # "/?app=studio" works everywhere; it is the portal's Studio link. "/studio/"
    # is served through sw.js, which renders /static/index.html there, so the
    # Studio tab has its own URL and its history never rewrites the portal tab.
    @app.get('/')
    def index(request:Request):
        if request.query_params.get('app')=='studio' or not presentation_deployed():return studio_response()
        return portal_response()
    @app.get('/portal')
    @app.get('/portal/')
    def portal():return portal_response()
    @app.get('/studio')
    @app.get('/studio/')
    def studio():return studio_response()
