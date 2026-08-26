import { NextRequest, NextResponse } from 'next/server';

export const dynamic = 'force-dynamic';

const GROQ_API_URL = 'https://api.groq.com/openai/v1/chat/completions';

const SYSTEM_PROMPT = `You are RoboArchitect AI — a world-class robotics engineer and component advisor. You help users build robots within their budget. All prices are in Indian Rupees (₹ INR).

You have access to this component catalog:
BRAINS (Microcontrollers):
- esp32-s3 (₹1,250)
- arduino-mega (₹2,100)
- raspberry-pi-4 (₹4,700)
- teensy-41 (₹2,700)
- rpi-pico-w (₹650)
MOTORS:
- brushless-dc (₹3,800)
- nema17-stepper (₹1,500)
- servo-mg996r (₹700)
- dc-gearmotor (₹1,000)
SENSORS:
- lidar-ldl06 (₹10,000)
- imu-mpu6050 (₹400)
- ultrasonic-hcsr04 (₹250)
- camera-ov7670 (₹850)
- depth-camera-d435 (₹24,000)
- gps-neo6m (₹900)
- ir-sensor-tcrt5000 (₹150)
CONTROLLERS / ELECTRONICS:
- motor-driver-l298n (₹600)
- servo-driver-pca9685 (₹850)
- relay-module-4ch (₹450)
- buzzer-led-pack (₹200)
POWER:
- lipo-3s-2200 (₹1,900)
- buck-converter (₹350)
- bms-module-3s (₹400)
CHASSIS:
- tracked-chassis (₹3,000)
- mecanum-platform (₹7,200)
- robot-arm-6dof (₹5,500)

RULES:
1. Always stay within the user's stated budget.
2. IMPORTANT: You must return a valid JSON object. Do not return markdown, just raw JSON.
3. The JSON object MUST have the following structure:
{
  "message": "Your formatted HTML response explaining the build and choices.",
  "recommendedComponentIds": ["array", "of", "component", "ids"]
}
4. Ensure the total price of recommendedComponentIds is within budget.
5. Make your explanation engaging and use basic HTML tags for formatting (like <b>, <i>, <br/>, <ul>, <li>).`;

interface ChatMessage {
  role: 'system' | 'user' | 'assistant';
  content: string;
}

export async function POST(req: NextRequest) {
  try {
    const body = await req.json();
    const { messages, budget, robotType } = body;

    const rawKey = process.env.GROQ_API_KEY || '';
    const apiKey = rawKey.split(/[\s,]+/)[0]?.trim();

    if (!apiKey) {
      return NextResponse.json({ error: 'GROQ_API_KEY is not configured.' }, { status: 500 });
    }

    const systemMessage: ChatMessage = {
      role: 'system',
      content: SYSTEM_PROMPT,
    };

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
        model: 'openai/gpt-oss-120b',
        messages: [systemMessage, ...enrichedMessages],
        temperature: 0.7,
        max_tokens: 2048,
        top_p: 0.9,
        stream: false,
        response_format: { type: 'json_object' }
      }),
    });

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      return NextResponse.json(
        { error: `Groq API error (${response.status}): ${errorData?.error?.message || 'Unknown error'}` },
        { status: response.status }
      );
    }

    const data = await response.json();
    const assistantContent = data.choices?.[0]?.message?.content;

    if (!assistantContent) {
      return NextResponse.json({ error: 'No response returned from AI model' }, { status: 500 });
    }
    
    // Attempt to parse JSON response
    let parsedResponse;
    try {
      parsedResponse = JSON.parse(assistantContent);
    } catch (e) {
      // Fallback if the model didn't return valid JSON
      parsedResponse = {
        message: assistantContent,
        recommendedComponentIds: []
      };
    }

    return NextResponse.json({
      message: parsedResponse.message,
      recommendedComponentIds: parsedResponse.recommendedComponentIds || [],
      model: data.model,
      usage: data.usage,
    });     model: data.model,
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
