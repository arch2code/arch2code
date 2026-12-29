#ifndef STRING_PING_PONG_H
#define STRING_PING_PONG_H
#include <array>
#include <string>
#include "q_assert.h"
#include "a2cMtSync.h"

class stringPingPong {
public:

    // Push with lvalue reference (copy)
    void push(const std::string& str) {
        a2c_mt::guard lk(m_mt_lock);
        Q_ASSERT_CTX(buffer[pushIndex].empty(), __func__,"Overflow: Buffer is already full");
        buffer[pushIndex] = str;
        pushIndex ^= 1;
    }
    // Push with rvalue reference (move)
    void push(std::string&& str) {
        a2c_mt::guard lk(m_mt_lock);
        Q_ASSERT_CTX(buffer[pushIndex].empty(), __func__, "Overflow: Buffer is already full");
        buffer[pushIndex] = std::move(str);
        pushIndex ^= 1;
    }
    std::string pop() {
        a2c_mt::guard lk(m_mt_lock);
        Q_ASSERT_CTX(!buffer[popIndex].empty(), __func__, "Underflow: Buffer is empty");
        std::string result = buffer[popIndex];
        buffer[popIndex].clear();
        popIndex ^= 1;
        return result;
    }
    bool isEmpty() const {
        a2c_mt::guard lk(m_mt_lock);
        return buffer[popIndex].empty();
    }
    bool isFull() const {
        a2c_mt::guard lk(m_mt_lock);
        return !buffer[pushIndex].empty();
    }
private:
    std::array<std::string, 2> buffer;
    int pushIndex = 0;
    int popIndex = 0;
    mutable a2c_mt::spinlock m_mt_lock;
};
#endif // STRING_PING_PONG_H