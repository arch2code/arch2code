#ifndef REGADDRESSES_H
#define REGADDRESSES_H
// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --project=apbDecode
// GENERATED_CODE_BEGIN --template=includes --section=addresses 
//instance base addresses
#define BASE_ADDR_TOP                  0x0
#define BASE_ADDR_UCPU                 0x0
#define BASE_ADDR_USOMERAPPER          0x0
#define BASE_ADDR_UAPBDECODE           0x0
#define BASE_ADDR_UBLOCKA              0x0
#define BASE_ADDR_UBLOCKB              0x1000000
#define BASE_ADDR_UBLOCKBREGS          0x0
#define BASE_ADDR_UBLOCKAREGS          0x0
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=includes --section=regAddresses
//register addresses
#define REG_BLOCKB_RWUN0B                   0x220
#define REG_BLOCKB_ROB                      0x228
#define REG_BLOCKB_RWALIGN                  0x230
#define REG_BLOCKB_RORSVD                   0x238
#define REG_BLOCKB_WOB                      0x240
#define REG_BLOCKB_ROWOECHO                 0x248
#define REG_BLOCKB_W1B                      0x250
#define REG_BLOCKB_WO1B                     0x258
#define REG_BLOCKB_ROWO1ECHO                0x260
#define REG_BLOCKB_W1ALIGN                  0x268
#define REG_BLOCKB_W1ARR                    0x200
#define REG_BLOCKB_W1ARR_STRIDE             0x8
#define REG_BLOCKB_W1ARR_COUNT              4
#define REG_BLOCKA_ROA                      0x240
#define REG_BLOCKA_RWUN0A                   0x248
#define REG_BLOCKA_ROUN0A                   0x250
#define REG_BLOCKA_EXTA                     0x258
#define REG_BLOCKA_RWARR                    0x200
#define REG_BLOCKA_RWARR_STRIDE             0x8
#define REG_BLOCKA_RWARR_COUNT              4
#define REG_BLOCKA_ROARR                    0x220
#define REG_BLOCKA_ROARR_STRIDE             0x8
#define REG_BLOCKA_ROARR_COUNT              4
//memories base addresses
#define REG_BLOCKA_BLOCKATABLE0             0x0
#define REG_BLOCKA_BLOCKATABLE1             0x100
#define REG_BLOCKB_BLOCKBTABLE              0x0
// GENERATED_CODE_END

#endif //REGADDRESSES_H

