// When things happen inside the nozzle, taken from the spoken words
import {at,TL,CLICKS} from 'film'
export const K={click1:CLICKS[0],slam:CLICKS[1]-.11,rise0:at('fuel rises')-.55,cover:at('the hole')+.05,lift0:at('lifts a')-.35,lift1:at('disc instead'),S5:at('the disc frees')-.13,ball:at('a latch')-.05,END:TL.end,...(TL.moments||{})}
