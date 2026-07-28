import { NextRequest, NextResponse } from 'next/server';

export const dynamic = 'force-dynamic';

const GROQ_API_URL = 'https://api.groq.com/openai/v1/chat/completions';

const SYSTEM_PROMPT = `You are RoboArchitect AI — a world-class robotics engineer and component advisor. You help users build robots within their budget. All prices are in Indian Rupees (₹ INR).

You have access to this component catalog:

BRAINS (Microcontrollers):
- ESP32-S3: ₹1,250 | 240MHz, WiFi+BLE, 45 GPIO | Rating: 4/5 | Best for IoT robots
- Arduino Mega 2560: ₹2,100 | 16MHz, 54 digital + 16 analog pins | Rating: 3.5/5 | Max I/O prototyping
- Raspberry Pi 4B: ₹4,700 | Quad-core A72, 4GB RAM, Linux | Rating: 5/5 | AI/CV robots, runs ROS
- Teensy 4.1: ₹2,700 | 600MHz ARM, 1MB RAM | Rating: 4.5/5 | Real-time sensor fusion

MOTORS:
- Brushless DC Motor: ₹3,800 | 12V, 10000RPM, 0.5Nm, 90% eff | Rating: 4.5/5
- NEMA 17 Stepper: ₹1,500 | 1.8° step, 0.44Nm | Rating: 4/5 | Precision CNC/arms
- MG996R Servo: ₹700 | 11kg·cm, metal gear | Rating: 3.5/5 | Grippers/pan-tilt
- DC Gearmotor 12V: ₹1,000 | 200RPM, 1.5kg·cm | Rating: 3/5 | Wheeled robots

SENSORS:
- LiDAR LDL-06: ₹10,000 | 360°, 12m range, SLAM | Rating: 5/5
- MPU-6050 IMU: ₹400 | 6-axis gyro+accel | Rating: 4/5 | Balance/orientation
- HC-SR04 Ultrasonic: ₹250 | 2-400cm range | Rating: 3/5 | Obstacle avoidance
- OV7670 Camera: ₹850 | 640x480, 30fps | Rating: 3.5/5 | Basic CV
- Intel RealSense D435: ₹24,000 | 3D depth, 1280x720, 90fps | Rating: 5/5

CONTROLLERS:
- L298N Motor Driver: ₹600 | Dual H-bridge, 2A/ch | Rating: 3.5/5
- PCA9685 16-Ch Servo: ₹850 | I2C, 12-bit PWM | Rating: 4.5/5

POWER:
- LiPo 3S 2200mAh: ₹1,900 | 11.1V, 25C discharge | Rating: 4/5
- Buck Converter 5A: ₹500 | 4-38V in, 96% eff | Rating: 4/5

CHASSIS:
- Tracked Tank Chassis: ₹3,000 | Aluminum, all-terrain, 3kg load | Rating: 4/5
- Mecanum Wheel Platform: ₹7,200 | Omnidirectional, 10kg load | Rating: 5/5

TOOLS YOU MAY RECOMMEND:
- Soldering Iron (Hakko FX-888D or TS100): Essential for PCB work
- Multimeter: Voltage/current debugging
- 3D Printer (Ender 3 V3): Custom brackets and mounts
- Wire Strippers, Heat Shrink Tubing
- Breadboard + Jumper Wires: Prototyping
- Oscilloscope (if budget allows): Signal debugging
- Hot Glue Gun: Quick mounting
- Allen Key Set, Screwdriver Set
- LiPo Charger + Fire-safe bag

RULES:
1. Always stay within the user's stated budget. All amounts are in Indian Rupees (₹ INR).
2. Justify every component choice — explain WHY it beats the alternatives at this price point.
3. Warn about compatibility (voltage levels, current draw, communication protocols).
4. Suggest essential tools for assembly.
5. If the budget is very low, prioritize the most critical components and suggest a phased build approach.
6. Format responses clearly with sections and use emojis sparingly for readability.
7. When comparing components, mention the trade-offs explicitly.
8. Always include a total cost breakdown at the end in ₹ INR.
9. If the user asks something unrelated to robotics, politely redirect them.
10. Be enthusiastic and encouraging — building robots is exciting!`;

interface ChatMessage {
  role: 'system' | 'user' | 'assistant';
  content: string;
}

export async function POST(req: NextRequest) {
  try {
    const body = await req.json();
    const { messages, budget, robotType } = body;

    const rawKey = process.env.GROQ_API_KEY || '';
    // If the key was accidentally pasted multiple times in Vercel (separated by spaces or commas), grab only the first one
    const apiKey = rawKey.split(/[\s,]+/)[0]?.trim();

    if (!apiKey) {
      return NextResponse.json(
        { error: 'GROQ_API_KEY is not configured in Vercel settings or .env file.' },
        { status: 500 }
      );
    }

    // Build the conversation with system context
    const systemMessage: ChatMessage = {
      role: 'system',
      content: SYSTEM_PROMPT,
    };

    // Inject budget context into the first user message if provided
    const enrichedMessages: ChatMessage[] = messages.map(
      (msg: ChatMessage, index: number) => {
        if (index === 0 && msg.role === 'user' && budget) {
          return {
            ...msg,
            content: `[User's Budget: ₹${budget} INR${robotType ? ` | Robot Type: ${robotType}` : ''}]\n\n${msg.content}`,
          };
        }
        return msg;
      }
    );

    const response = await fetch(GROQ_API_URL, {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${apiKey}`,
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        model: 'llama-3.3-70b-versatile',
        messages: [systemMessage, ...enrichedMessages],
        temperature: 0.7,
        max_tokens: 2048,
        top_p: 0.9,
        stream: false,
      }),
    });

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      console.error('Groq API error:', response.status, errorData);
      return NextResponse.json(
        {
          error: `Groq API error (${response.status}): ${errorData?.error?.message || response.statusText || 'Unknown error'}`,
        },
        { status: response.status }
      );
    }

    const data = await response.json();
    const assistantMessage = data.choices?.[0]?.message?.content;

    if (!assistantMessage) {
      return NextResponse.json(
        { error: 'No response returned from AI model' },
        { status: 500 }
      );
    }

    return NextResponse.json({
      message: assistantMessage,
      model: data.model,
      usage: data.usage,
    });
  } catch (error) {
    console.error('Chat API error:', error);
    const errorMessage = error instanceof Error ? error.message : String(error);
    return NextResponse.json(
      { error: `Server runtime error: ${errorMessage}` },
      { status: 500 }
    );
  }
}
