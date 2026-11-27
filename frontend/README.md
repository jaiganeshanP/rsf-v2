# RoleSkillMap Web

Next.js App Router frontend. This folder is the frontend deploy root.

## Production deployment

- Build the container with this folder as its context: `docker build -t roleskillmap-web --build-arg NEXT_PUBLIC_API_BASE_URL=https://api.example.com --build-arg API_PROXY_TARGET=https://api.example.com .`
- Replace `https://api.example.com` with the public backend URL. Both values are consumed while building the image.
- Run the image on port `3000`; it serves the optimized standalone Next.js build.
- Configure the backend `CORS_ORIGINS` with the frontend origin, even when the frontend proxies browser API requests.

Do not put secrets in `NEXT_PUBLIC_*` variables; values with that prefix are embedded in browser code.

## Local development

Run `npm ci` and `npm run dev`. From the repository root, `docker compose up --build` starts the local development stack.
