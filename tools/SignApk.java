import java.io.*;
import java.nio.file.*;
import java.security.*;
import java.security.cert.X509Certificate;
import java.util.*;
import com.android.apksig.ApkSigner;
import com.android.apksig.ApkVerifier;
public class SignApk {
 public static void main(String[] args) throws Exception {
  Path home=Path.of(System.getProperty("user.home"),".local/share/ghostkeys-release");
  char[] password=Files.readString(home.resolve("signing-password")).strip().toCharArray();
  KeyStore store=KeyStore.getInstance("PKCS12");try(InputStream in=Files.newInputStream(home.resolve("ghostkeys-release.p12"))){store.load(in,password);}
  PrivateKey key=(PrivateKey)store.getKey("ghostkeys",password);
  X509Certificate cert=(X509Certificate)store.getCertificate("ghostkeys");Arrays.fill(password,'\0');
  var config=new ApkSigner.SignerConfig.Builder("GhostKeys",key,List.of(cert)).build();
  new ApkSigner.Builder(List.of(config)).setInputApk(new File(args[0])).setOutputApk(new File(args[1]))
   .setMinSdkVersion(26).setV1SigningEnabled(true).setV2SigningEnabled(true).setV3SigningEnabled(true).setV4SigningEnabled(false).build().sign();
  var result=new ApkVerifier.Builder(new File(args[1])).setMinCheckedPlatformVersion(26).build().verify();
  if(!result.isVerified())throw new Exception("APK signature validation failed: "+result.getErrors());
  var hex=HexFormat.of();
  String fingerprint=hex.formatHex(MessageDigest.getInstance("SHA-256").digest(cert.getEncoded()));
  Files.writeString(home.resolve("certificate-sha256.txt"),fingerprint+"\n");
  System.out.println("Verified APK v1/v2/v3 signing; certificate SHA256: "+fingerprint);
 }
}
