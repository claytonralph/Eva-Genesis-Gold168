#include "gold168.h"
#include "params.h"
#include <openssl/evp.h>
#include <openssl/crypto.h>
#include <string.h>
/* Independent polynomial-product implementation, not the Python lookup tables. */
static uint8_t mul(uint8_t a,uint8_t b){
    unsigned p=0;
    for(unsigned i=0;i<7;i++) if((b>>i)&1u) p^=(unsigned)a<<i;
    for(int i=12;i>=7;i--) if((p>>i)&1u) p^=131u<<(i-7);
    return (uint8_t)p;
}
static uint8_t power(uint8_t a,unsigned e){
    uint8_t v=1;
    for(unsigned i=0;i<7;i++){if((e>>i)&1u)v=mul(v,a);a=mul(a,a);}
    return v;
}
static void unpack(const uint8_t *b,uint8_t w[24]){
    for(unsigned i=0;i<24;i++){w[i]=0;for(unsigned j=0;j<7;j++){unsigned k=7*i+j;w[i]|=((b[k/8]>>(k%8))&1u)<<j;}}
}
static void pack(const uint8_t w[24],uint8_t b[21]){
    memset(b,0,21);for(unsigned i=0;i<24;i++)for(unsigned j=0;j<7;j++){unsigned k=7*i+j;b[k/8]|=((w[i]>>j)&1u)<<(k%8);}
}
static const uint8_t *matrix(unsigned a,unsigned g,int inv){
    if(!a){if(!g)return inv?m001:m000;return inv?m011:m010;}
    if(!g)return inv?m101:m100;
    return inv?m111:m110;
}
static void diffuse(uint8_t w[24],unsigned a,int inv){
    unsigned n=a?4:6, groups=24/n;
    for(unsigned g=0;g<groups;g++){
        uint8_t x[6]={0},y[6]={0};const uint8_t *m=matrix(a,g%2,inv);
        for(unsigned i=0;i<n;i++)x[i]=w[a?6*i+g:6*g+i];
        if(inv)x[0]^=(x[0]>>1)&1u;
        for(unsigned i=0;i<n;i++)for(unsigned j=0;j<n;j++)y[i]^=mul(m[i*n+j],x[j]);
        if(!inv)y[0]^=(y[0]>>1)&1u;
        for(unsigned i=0;i<n;i++)w[a?6*i+g:6*g+i]=y[i];
        OPENSSL_cleanse(x,sizeof x);OPENSSL_cleanse(y,sizeof y);
    }
}
int gold168_block(unsigned rounds,int inverse,const uint8_t *key,size_t key_len,
 const uint8_t *input,size_t input_len,uint8_t *output,size_t output_len){
    if(!key||!input||!output||key_len!=32||input_len!=21||output_len!=21||(inverse!=0&&inverse!=1))return 0;
    const uint8_t *domain;size_t dlen;
    switch(rounds){case 12:domain=domain12;dlen=sizeof domain12;break;case 20:domain=domain20;dlen=sizeof domain20;break;case 24:domain=domain24;dlen=sizeof domain24;break;default:return 0;}
    uint8_t raw[525]={0},w[24]={0},k[24]={0},result[21]={0};
    EVP_MD_CTX *ctx=EVP_MD_CTX_new();int ok=0;
    if(!ctx)goto end;
    if(EVP_DigestInit_ex(ctx,EVP_shake256(),NULL)!=1||EVP_DigestUpdate(ctx,domain,dlen)!=1||EVP_DigestUpdate(ctx,key,32)!=1||EVP_DigestFinalXOF(ctx,raw,21*(rounds+1))!=1)goto end;
    unpack(input,w);
    if(inverse){unpack(raw+21*rounds,k);for(unsigned i=0;i<24;i++)w[i]^=k[i];
       for(unsigned r=rounds;r>0;){--r;diffuse(w,r%2,1);unpack(raw+21*r,k);for(unsigned i=0;i<24;i++)w[i]=power(w[i],85)^k[i];}}
    else{for(unsigned r=0;r<rounds;r++){unpack(raw+21*r,k);for(unsigned i=0;i<24;i++)w[i]=power(w[i]^k[i],3);diffuse(w,r%2,0);}unpack(raw+21*rounds,k);for(unsigned i=0;i<24;i++)w[i]^=k[i];}
    pack(w,result);memcpy(output,result,21);ok=1;
end:
    EVP_MD_CTX_free(ctx);OPENSSL_cleanse(raw,sizeof raw);OPENSSL_cleanse(w,sizeof w);OPENSSL_cleanse(k,sizeof k);OPENSSL_cleanse(result,sizeof result);return ok;
}
