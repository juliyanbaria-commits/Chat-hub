const express = require('express');
const http = require('http');
const { Server } = require('socket.io');

const app = express()
const http1 = http.createServer(app)
const io = new Server(http1) 

// app.use(express.static("public"));

io.on("connection", (socket)=>{
    console.log("a user connected:",socket.id," with name: ",username)

    socket.on("chat message", (msg)=>{
        // data = { username, message }
        io.emit("chat message",msg)
    })

    socket.on("disconnect" ,()=>{
        console.log("user disconnected:",socket.id)
    })
})

http1.listen(3000,()=>{
    console.log("server is running on http://localhost:3000");
})