const express = require('express');
const fs = require('fs');
const path = require('path');
const cors = require('cors');
const ffmpeg = require('fluent-ffmpeg');

const app = express();
const PORT = process.env.PORT || 3000;

// Middleware
app.use(cors());
app.use(express.json());

// Directory containing uploaded videos
const UPLOADS_DIR = path.join(__dirname, 'uploads');

/**
 * API: List all available videos
 * GET /api/videos
 * Returns: Array of video objects with name and path
 */
app.get('/api/videos', (req, res) => {
    try {
        // Check if uploads directory exists
        if (!fs.existsSync(UPLOADS_DIR)) {
            return res.status(404).json({
                error: 'Uploads directory not found',
                videos: []
            });
        }

        // Read all files from uploads directory
        const files = fs.readdirSync(UPLOADS_DIR);

        // Filter video files (mp4, avi, mov, mkv)
        const videoExtensions = ['.mp4', '.avi', '.mov', '.mkv', '.m4v', '.asf'];
        const videos = files
            .filter(file => {
                const ext = path.extname(file).toLowerCase();
                return videoExtensions.includes(ext);
            })
            .map(file => ({
                name: file,
                path: `/api/stream/${encodeURIComponent(file)}`,
                fullPath: path.join(UPLOADS_DIR, file)
            }));

        res.json({
            success: true,
            count: videos.length,
            videos: videos
        });
    } catch (error) {
        console.error('Error listing videos:', error);
        res.status(500).json({
            error: 'Failed to list videos',
            message: error.message
        });
    }
});

/**
 * API: Stream video as MJPEG
 * GET /api/stream/:videoName
 * This creates a real-time MJPEG stream that Python can consume with OpenCV
 */
app.get('/api/stream/:videoName', (req, res) => {
    try {
        const videoName = decodeURIComponent(req.params.videoName);
        const videoPath = path.join(UPLOADS_DIR, videoName);

        // Security check: ensure the path is within uploads directory
        const resolvedPath = path.resolve(videoPath);
        const uploadsPath = path.resolve(UPLOADS_DIR);
        if (!resolvedPath.startsWith(uploadsPath)) {
            return res.status(403).json({ error: 'Access denied' });
        }

        // Check if video exists
        if (!fs.existsSync(videoPath)) {
            return res.status(404).json({
                error: 'Video not found',
                path: videoName
            });
        }

        console.log('\n' + '='.repeat(60));
        console.log(`🔴 LIVE STREAM STARTED: ${videoName}`);
        console.log('='.repeat(60));

        // Set response headers for MJPEG stream
        res.writeHead(200, {
            'Content-Type': 'multipart/x-mixed-replace; boundary=--jpgboundary',
            'Cache-Control': 'no-cache',
            'Connection': 'close',
            'Pragma': 'no-cache'
        });

        // Track if stream was killed and frame count
        let streamKilled = false;
        let frameCount = 0;
        let lastLogTime = Date.now();
        let fps = 0;

        // Use FFmpeg to extract frames as images
        const command = ffmpeg(videoPath)
            .outputOptions([
                '-f', 'image2pipe',
                '-vcodec', 'mjpeg',
                '-q:v', '3',
                '-r', '25'
            ])
            .on('start', (commandLine) => {
                console.log(`📹 FFmpeg started`);
            })
            .on('error', (err) => {
                if (!streamKilled) {
                    console.error('\n❌ FFmpeg error:', err.message);
                    console.log('='.repeat(60) + '\n');
                }
            })
            .on('end', () => {
                if (!streamKilled) {
                    console.log(`\n✅ Stream completed for: ${videoName}`);
                    console.log(`📊 Total frames streamed: ${frameCount}`);
                    console.log('='.repeat(60) + '\n');
                }
            });

        // Get the output stream
        const ffmpegStream = command.pipe();

        let buffer = Buffer.alloc(0);
        const SOI = Buffer.from([0xFF, 0xD8]); // JPEG start marker
        const EOI = Buffer.from([0xFF, 0xD9]); // JPEG end marker

        ffmpegStream.on('data', (chunk) => {
            buffer = Buffer.concat([buffer, chunk]);

            // Look for complete JPEG frames
            while (true) {
                const startIndex = buffer.indexOf(SOI);
                if (startIndex === -1) break;

                const endIndex = buffer.indexOf(EOI, startIndex + 2);
                if (endIndex === -1) break;

                // Extract complete JPEG frame
                const frame = buffer.slice(startIndex, endIndex + 2);
                buffer = buffer.slice(endIndex + 2);

                // Send frame with MJPEG boundaries
                try {
                    res.write('--jpgboundary\r\n');
                    res.write('Content-Type: image/jpeg\r\n');
                    res.write(`Content-Length: ${frame.length}\r\n\r\n`);
                    res.write(frame);
                    res.write('\r\n');

                    frameCount++;

                    // Log progress every second
                    const now = Date.now();
                    if (now - lastLogTime >= 1000) {
                        fps = Math.round(frameCount / ((now - lastLogTime) / 1000));
                        process.stdout.write(`\r🎬 Streaming: Frame ${frameCount} | FPS: ${fps} | Size: ${(frame.length / 1024).toFixed(1)}KB`);
                        lastLogTime = now;
                    }
                } catch (e) {
                    streamKilled = true;
                    command.kill('SIGTERM');
                    break;
                }
            }
        });

        ffmpegStream.on('end', () => {
            if (!res.finished) {
                res.end();
            }
        });

        // Handle client disconnect
        req.on('close', () => {
            console.log(`\n\n⏹️  Client disconnected | Total frames sent: ${frameCount}`);
            console.log('='.repeat(60) + '\n');
            streamKilled = true;
            try {
                command.kill('SIGTERM');
            } catch (e) {
                // Ignore
            }
        });

    } catch (error) {
        console.error('Stream error:', error);
        if (!res.headersSent) {
            res.status(500).json({
                error: 'Stream failed',
                message: error.message
            });
        }
    }
});

/**
 * API: Stream video with frame extraction (for Python OpenCV)
 * GET /api/stream-frames/:videoName
 * Streams individual JPEG frames with boundary markers
 */
app.get('/api/stream-frames/:videoName', (req, res) => {
    try {
        const videoName = decodeURIComponent(req.params.videoName);
        const videoPath = path.join(UPLOADS_DIR, videoName);
        const fps = parseInt(req.query.fps) || 30;  // Default 30 fps

        // Security check
        const resolvedPath = path.resolve(videoPath);
        const uploadsPath = path.resolve(UPLOADS_DIR);
        if (!resolvedPath.startsWith(uploadsPath)) {
            return res.status(403).json({ error: 'Access denied' });
        }

        // Check if video exists
        if (!fs.existsSync(videoPath)) {
            return res.status(404).json({ error: 'Video not found' });
        }

        console.log(`Starting frame stream for: ${videoName} at ${fps} fps`);

        // Set headers for MJPEG stream
        res.writeHead(200, {
            'Content-Type': 'multipart/x-mixed-replace; boundary=frame',
            'Cache-Control': 'no-cache',
            'Connection': 'keep-alive'
        });

        // FFmpeg process to extract frames
        const ffmpegProcess = ffmpeg(videoPath)
            .outputOptions([
                '-f image2pipe',
                '-vcodec mjpeg',
                `-r ${fps}`,
                '-q:v 3'
            ])
            .on('error', (err) => {
                console.error('FFmpeg error:', err.message);
                if (!res.headersSent) {
                    res.status(500).end();
                }
            })
            .on('end', () => {
                console.log(`Frame stream ended: ${videoName}`);
                res.end();
            });

        // Stream frames with boundary markers
        const outputStream = ffmpegProcess.pipe();

        let buffer = Buffer.alloc(0);
        outputStream.on('data', (chunk) => {
            buffer = Buffer.concat([buffer, chunk]);

            // Look for JPEG end marker (FFD9)
            let endIndex;
            while ((endIndex = buffer.indexOf(Buffer.from([0xFF, 0xD9]))) !== -1) {
                const frame = buffer.slice(0, endIndex + 2);
                buffer = buffer.slice(endIndex + 2);

                // Write frame with boundary
                res.write('--frame\r\n');
                res.write('Content-Type: image/jpeg\r\n');
                res.write(`Content-Length: ${frame.length}\r\n\r\n`);
                res.write(frame);
                res.write('\r\n');
            }
        });

        // Handle client disconnect
        req.on('close', () => {
            console.log(`Client disconnected from frame stream: ${videoName}`);
            ffmpegProcess.kill('SIGKILL');
        });

    } catch (error) {
        console.error('Frame stream error:', error);
        if (!res.headersSent) {
            res.status(500).json({ error: 'Stream failed' });
        }
    }
});

/**
 * Health check endpoint
 */
app.get('/health', (req, res) => {
    res.json({
        status: 'ok',
        service: 'Football Analytics Stream Server',
        version: '1.0.0'
    });
});

/**
 * Root endpoint
 */
app.get('/', (req, res) => {
    res.json({
        message: 'Football Analytics Video Streaming Server',
        endpoints: {
            'GET /api/videos': 'List all available videos',
            'GET /api/stream/:videoName': 'Stream video as MJPEG',
            'GET /api/stream-frames/:videoName': 'Stream frames with boundaries',
            'GET /health': 'Health check'
        }
    });
});

// Error handling middleware
app.use((err, req, res, next) => {
    console.error('Server error:', err);
    res.status(500).json({
        error: 'Internal server error',
        message: err.message
    });
});

// Start server
app.listen(PORT, () => {
    console.log('='.repeat(60));
    console.log(`🎥 Football Analytics Stream Server`);
    console.log(`🚀 Server running on http://localhost:${PORT}`);
    console.log(`📁 Serving videos from: ${UPLOADS_DIR}`);
    console.log('='.repeat(60));
    console.log('Available endpoints:');
    console.log(`  - GET http://localhost:${PORT}/api/videos`);
    console.log(`  - GET http://localhost:${PORT}/api/stream/:videoName`);
    console.log(`  - GET http://localhost:${PORT}/api/stream-frames/:videoName`);
    console.log('='.repeat(60));
});

// Graceful shutdown
process.on('SIGINT', () => {
    console.log('\n🛑 Shutting down server...');
    process.exit(0);
});

process.on('SIGTERM', () => {
    console.log('\n🛑 Shutting down server...');
    process.exit(0);
});
