import 'package:dsh_client/dsh_client.dart';
import 'package:flutter_test/flutter_test.dart';
void main(){test('Qwen subscription wire ID and plan status are parsed',(){final status=SubscriptionStatus.fromJson(Subscription.qwen,{'signedIn':true,'account':'qwen@example.test','plan':'Plus','planEnabled':true});expect(Subscription.qwen.wire,'qwen-subscription');expect(status.subscription,Subscription.qwen);expect(status.account,'qwen@example.test');expect(status.plan,'Plus');expect(status.planEnabled,isTrue);});}
