const { io } = require('socket.io-client');
const readline = require('readline');

const socket = io("http://localhost:3000");

const rl = readline.createInterface({
    input: process.stdin,
    output: process.stdout,
});

let username = ""

// socket.on("connection", ()=>{
//     console.log("user connected...");
// })

rl.question("\nenter your username:",(name)=>{
    username = name.trim() || "Annoymous";
    rl.setPrompt("> ");
    rl.prompt()
})

socket.on("chat message",(data)=>{
    const {username,message} = data;
    console.log(`\n💬 ${username}: ${message}`);
    rl.prompt();
})

rl.on("line",(input)=>{
    if(!input.trim()){
        rl.prompt();
        return;
    }

    socket.emit("chat message",{
        username,
        message: input
    })

    rl.prompt();
})

socket.on("disconnect",()=>{
    console.log("\nuser diconnected from server")
    process.exit(0);
})