#include <Wire.h>
#include <Adafruit_PWMServoDriver.h>

Adafruit_PWMServoDriver pwm = Adafruit_PWMServoDriver(0x40);

#define SERVO_MIN 150
#define SERVO_MAX 600

int servoChannels[5] = {0,1,2,3,4};  // thumb → pinky

String inputBuffer = "";

int degreeToPulse(int deg){
  return map(deg,0,180,SERVO_MIN,SERVO_MAX);
}

void setServo(int ch, int deg){
  pwm.setPWM(ch,0,degreeToPulse(deg));
}

void processLine(String line){
  int f[5];

  if(sscanf(line.c_str(), "%d,%d,%d,%d,%d",
            &f[0],&f[1],&f[2],&f[3],&f[4]) == 5){

    Serial.print("Received: ");
    Serial.println(line);

    for(int i=0;i<5;i++){
      if(f[i] == 1)
        setServo(servoChannels[i],180);
      else
        setServo(servoChannels[i],0);
    }
  }
}

void setup(){
  Serial.begin(115200);

  Wire.begin(21,22);
  pwm.begin();
  pwm.setPWMFreq(50);

  delay(1000);
  Serial.println("READY");
}

void loop(){

  while(Serial.available()){
    char c = Serial.read();

    if(c == '\n'){
      processLine(inputBuffer);
      inputBuffer = "";
    }
    else{
      inputBuffer += c;
    }
  }
}